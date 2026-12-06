"""Contynuity router — deterministic, offline reference implementation.

Rules, in order:
  1. Refuse to guess. Unknown program, role, category or context returns manual_review_required.
  2. Sensitive routes require explicit context. Absent context is never inferred.
  3. A stale registry (older than MAX_AGE_DAYS) is refused rather than routed on.
  4. Only connections with lifecycle=active and routing_status=enabled are ever returned.
  5. A connection is returned only if it matches program AND category AND role.

The router returns official destinations. It returns no case status, no eligibility
determination, and it makes no network request. The caller establishes authorization.
"""
from __future__ import annotations

import json
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_AGE_DAYS = 90

# Routes that cannot be resolved without the caller stating their circumstances.
SENSITIVE_CONTEXTS = {
    "application_access": ("shelter", "community"),
    "arrears": ("eviction_filed", "no_proceeding", "authorized_transaction"),
    "urgent_legal": ("deadline_pending", "no_deadline"),
    "property_offer": ("authorized_transaction", "no_offer"),
    "recurring_payments": ("authorized_transaction",),
    "initial_payments": ("authorized_transaction",),
    "special_assistance": ("authorized_transaction",),
    "provider_access": ("authorized_transaction",),
}

# Channels that must never be handed to an owner/agent, and who they belong to.
OWNER_ONLY = {"CON-013"}


def _load(rel: str):
    return json.loads((ROOT / rel).read_text())


def _registry():
    return _load("data/agency-connection-registry.json")


def _rules():
    return _load("data/routing-rules.json")


def _as_of(value: str | None) -> date:
    if not value:
        return date.today()
    return datetime.strptime(value[:10], "%Y-%m-%d").date()


def _refuse(reason: str, detail: str, as_of: str) -> dict:
    return {
        "status": "manual_review_required",
        "reason": reason,
        "detail": detail,
        "as_of": as_of,
        "connections": [],
        "disclosure": (
            "No official destination was returned. This router does not infer "
            "circumstances, does not determine eligibility, and does not provide "
            "case status. If a deadline is imminent, contact the relevant official "
            "channel directly."
        ),
    }


def route(program: str, role: str, category: str, context: str,
          as_of: str | None = None) -> dict:
    """Return the official destinations for one stated administrative problem."""
    stamp = as_of or date.today().isoformat()
    reg = _registry()

    # rule 3 — freshness
    verified = _as_of(reg.get("last_verified"))
    if (_as_of(stamp) - verified).days > MAX_AGE_DAYS:
        return _refuse(
            "registry_stale",
            f"Registry last verified {reg.get('last_verified')}; "
            f"max age is {MAX_AGE_DAYS} days. Reverify before routing.",
            stamp,
        )

    programs = {p["id"] for p in reg.get("programs_in_scope", [])}
    categories = {k["id"] for k in reg.get("problem_categories", [])}
    roles = {"renter", "landlord", "managing_agent", "broker", "provider", "navigator"}

    # rule 1 — refuse to guess
    if program not in programs:
        return _refuse("unknown_program", f"{program!r} is not in this registry.", stamp)
    if category not in categories:
        return _refuse("unknown_category", f"{category!r} is not a known problem category.", stamp)
    if role not in roles:
        return _refuse("unknown_role", f"{role!r} is not a known participant role.", stamp)

    # rule 2 — sensitive routes need stated context
    allowed = SENSITIVE_CONTEXTS.get(category)
    if allowed and context not in allowed:
        return _refuse(
            "context_required",
            f"{category!r} requires one of {list(allowed)}; got {context!r}.",
            stamp,
        )

    by_id = {c["registry_id"]: c for c in reg.get("connections", [])}
    rules = _rules()

    hits = []
    for r in rules:
        if r["program"] != program:
            continue
        if r["category"] != category:
            continue
        if role not in r["roles"]:
            continue
        want = r.get("context")
        if want and want != context:
            continue
        for cid in r["connections"]:
            c = by_id.get(cid)
            # rule 4
            if not c or c.get("lifecycle") != "active" or c.get("routing_status") != "enabled":
                continue
            # rule 5
            if program not in c.get("programs", []):
                continue
            if category not in c.get("problem_categories", []):
                continue
            if role not in c.get("applicable_roles", []):
                continue
            if cid in OWNER_ONLY and role != "landlord":
                continue
            hits.append(cid)

    seen, ordered = set(), []
    for cid in hits:
        if cid not in seen:
            seen.add(cid)
            ordered.append(cid)

    if not ordered:
        return _refuse(
            "no_matching_connection",
            f"No enabled connection matches {program}/{role}/{category}/{context}.",
            stamp,
        )

    out = []
    for cid in ordered:
        c = by_id[cid]
        out.append({
            "registry_id": cid,
            "function": c["function"],
            "responsible_channel": c["responsible_channel"],
            "official_connection_name": c.get("official_connection_name"),
            "official_connection_url": c.get("official_connection_url"),
            "contact_phone": c.get("contact_phone"),
            "hours": c.get("hours"),
            "channel_type": c.get("channel_type"),
            "required_documents": c.get("required_documents", []),
            "authorization_required": c.get("authorization_required"),
            "resolution_criteria": c.get("resolution_criteria"),
            "fallback_connection_id": c.get("fallback_connection_id"),
            "verification_level": c["verification_level"],
            "source_refs": c["source_refs"],
            "last_verified_at": c.get("last_verified_at"),
        })

    return {
        "status": "routed",
        "as_of": stamp,
        "program": program,
        "role": role,
        "category": category,
        "context": context,
        "connections": out,
        "disclosure": (
            "Official destinations only. Not a case status, not an eligibility "
            "determination, not legal advice. Published-source verification is not "
            "operational testing. The caller must establish authorization."
        ),
    }


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 5:
        print(__doc__)
        print("usage: python src/router.py <program> <role> <category> <context> [--as-of YYYY-MM-DD]")
        raise SystemExit(2)

    _as_of_arg = None
    if "--as-of" in sys.argv:
        i = sys.argv.index("--as-of")
        _as_of_arg = sys.argv[i + 1]

    print(json.dumps(route(*sys.argv[1:5], as_of=_as_of_arg), indent=2))
