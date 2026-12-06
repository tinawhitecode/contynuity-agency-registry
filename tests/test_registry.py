"""Contynuity registry tests.

These run entirely offline. They validate the registry, the routing rules and the
worked example against the schemas in schema/, and they exercise the router's
fail-closed behaviour.

Run from the repository root:
    python -m unittest discover -s tests -v
"""
import copy
import csv
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from router import route  # noqa: E402


def load(rel):
    return json.loads((ROOT / rel).read_text())


REG = load("data/agency-connection-registry.json")
EX = load("examples/payment-discrepancy-record.json")
RULES = load("data/routing-rules.json")

C = {c["registry_id"]: c for c in REG["connections"]}
SRC = {s["id"] for s in REG["source_references"]}
SRC |= {s["id"] for s in REG.get("evidence_sources", {}).get("sources", [])}
PROG = {p["id"] for p in REG["programs_in_scope"]}
CAT = {k["id"] for k in REG["problem_categories"]}
DAY = "2026-12-04"


class Registry(unittest.TestCase):
    def test_schemas(self):
        """Every document validates against its own schema."""
        try:
            from jsonschema import Draft7Validator, FormatChecker
        except ImportError:  # pragma: no cover
            self.skipTest("jsonschema not installed")

        for name, doc in (("agency-connection-registry", REG),
                          ("housing-passport", EX)):
            sch = load(f"schema/{name}.schema.json")
            Draft7Validator.check_schema(sch)
            Draft7Validator(sch, format_checker=FormatChecker()).validate(doc)

        ev = load("schema/administrative-event.schema.json")
        Draft7Validator.check_schema(ev)
        v = Draft7Validator(ev, format_checker=FormatChecker())
        for e in EX["events"]:
            v.validate(e)

    def test_unique_ids(self):
        self.assertEqual(len(C), len(REG["connections"]))
        self.assertEqual(len(SRC), len(REG["source_references"])
                         + len(REG.get("evidence_sources", {}).get("sources", [])))
        self.assertEqual(len({r["id"] for r in RULES}), len(RULES))

    def test_connection_required_fields(self):
        """Every connection carries all fields the schema requires."""
        sch = load("schema/agency-connection-registry.schema.json")
        req = sch["definitions"]["connection"]["required"]
        for c in REG["connections"]:
            missing = [f for f in req if f not in c]
            self.assertEqual(missing, [], f"{c['registry_id']} missing {missing}")

    def test_references_resolve(self):
        for c in C.values():
            self.assertTrue(set(c["source_refs"]) <= SRC, c["registry_id"])
            self.assertTrue(set(c["programs"]) <= PROG, c["registry_id"])
            self.assertTrue(set(c["problem_categories"]) <= CAT, c["registry_id"])
            fb = c.get("fallback_connection_id")
            if fb:
                self.assertIn(fb, C, c["registry_id"])

    def test_categories_cited(self):
        for k in REG["problem_categories"]:
            self.assertTrue(k.get("source_ref"), f"{k['id']} has no source_ref")

    def test_categories_covered(self):
        used = {k for c in C.values() for k in c["problem_categories"]}
        self.assertEqual(CAT, used)

    def test_csv_ids(self):
        with (ROOT / "data/agency-connection-registry.csv").open() as f:
            self.assertEqual(set(C), {r["registry_id"] for r in csv.DictReader(f)})

    def test_all_rules_compatible(self):
        """Every routing rule agrees with the connection it points at."""
        for r in RULES:
            for i in r["connections"]:
                c = C[i]
                self.assertIn(r["program"], c["programs"], f"{r['id']}:{i} program")
                self.assertIn(r["category"], c["problem_categories"],
                              f"{r['id']}:{i} category")
                self.assertTrue(set(r["roles"]) <= set(c["applicable_roles"]),
                                f"{r['id']}:{i} roles")

    def test_no_route_collisions(self):
        """Two rules may share a route key only if their roles are disjoint."""
        seen = {}
        for r in RULES:
            key = (r["program"], r["category"], r["context"])
            for role in r["roles"]:
                self.assertNotIn((key, role), seen,
                                 f"{key} role {role} claimed twice")
                seen[(key, role)] = r["id"]

    def test_every_connection_reachable(self):
        used = {i for r in RULES for i in r["connections"]}
        self.assertEqual(set(C), used, f"unreachable: {sorted(set(C) - used)}")


class EventFormat(unittest.TestCase):
    def test_event_links(self):
        ids = {e["event_id"] for e in EX["events"]}
        self.assertEqual(len(ids), len(EX["events"]))
        for e in EX["events"]:
            self.assertEqual(e["record_id"], EX["record_id"])
            links = (e["verification"].get("reconciliation_with", [])
                     + e["verification"].get("contradicts", []))
            self.assertTrue(set(links) <= ids, e["event_id"])
            self.assertIn(e["next_action"]["registry_id"], C)

    def test_no_machine_resolved(self):
        """A machine may never mark an event resolved."""
        for e in EX["events"]:
            if e["verification"]["status"] == "resolved":
                self.assertTrue(e["verification"].get("human_reviewed"))
                self.assertNotEqual(e["verification"].get("reviewed_by_role"),
                                    "system")

    def test_human_review_required(self):
        """An otherwise-valid resolved event is rejected without a human reviewer.

        Built from scratch so the ONLY failing condition is human review --
        asserting on a hand-picked fixture would pass for the wrong reason.
        """
        try:
            from jsonschema import Draft7Validator
        except ImportError:  # pragma: no cover
            self.skipTest("jsonschema not installed")

        ev = load("schema/administrative-event.schema.json")
        v = Draft7Validator(ev)

        good = {
            "event_id": "EVT-X", "record_id": "PP-X",
            "event_type": "issue_resolved",
            "occurred_at": "2026-12-04T00:00:00-05:00",
            "recorded_at": "2026-12-04T00:00:00-05:00",
            "recorded_by": {"role": "landlord"},
            "assertion": {"claim": "x", "claimed_by": "landlord"},
            "permissions": {"visibility": "private_to_recorder",
                            "shared_with": [], "revocable": True},
            "verification": {"status": "resolved", "human_reviewed": False,
                             "reviewed_by_role": None, "reviewed_at": None},
        }
        self.assertFalse(v.is_valid(good), "machine may not resolve")

        good["verification"] = {"status": "resolved", "human_reviewed": True,
                                "reviewed_by_role": "system",
                                "reviewed_at": "2026-12-04T00:00:00-05:00"}
        self.assertFalse(v.is_valid(good), "system may not review")

        good["verification"] = {"status": "resolved", "human_reviewed": True,
                                "reviewed_by_role": "provider",
                                "reviewed_at": "2026-12-04T00:00:00-05:00"}
        self.assertTrue(v.is_valid(good), "human review should be accepted")

    def test_permissions_required(self):
        try:
            from jsonschema import Draft7Validator
        except ImportError:  # pragma: no cover
            self.skipTest("jsonschema not installed")

        ev = load("schema/administrative-event.schema.json")
        v = Draft7Validator(ev)
        e = copy.deepcopy(EX["events"][0])
        del e["permissions"]
        self.assertFalse(v.is_valid(e))


class Router(unittest.TestCase):
    def test_landlord_payment(self):
        out = route("cityfheps", "landlord", "recurring_payments",
                    "authorized_transaction", DAY)
        self.assertEqual(out["status"], "routed")
        self.assertEqual(out["connections"][0]["registry_id"], "CON-008")

    def test_owner_channel_never_reaches_renter(self):
        out = route("cityfheps", "renter", "arrears", "eviction_filed", DAY)
        self.assertNotIn("CON-013", [x["registry_id"] for x in out["connections"]])

    def test_application_context(self):
        shelter = route("cityfheps", "renter", "application_access", "shelter", DAY)
        self.assertEqual(shelter["connections"][0]["registry_id"], "CON-002")
        community = route("cityfheps", "renter", "application_access",
                          "community", DAY)
        self.assertEqual(community["connections"][0]["registry_id"], "CON-001")

    def test_missing_context_refused(self):
        out = route("fheps", "renter", "arrears", "unknown", DAY)
        self.assertEqual(out["status"], "manual_review_required")
        self.assertEqual(out["connections"], [])

    def test_unknown_program_refused(self):
        out = route("nycha_hcv", "landlord", "recurring_payments",
                    "authorized_transaction", DAY)
        self.assertEqual(out["status"], "manual_review_required")
        self.assertEqual(out["reason"], "unknown_program")

    def test_stale_registry_refused(self):
        out = route("cityfheps", "landlord", "recurring_payments",
                    "authorized_transaction", "2027-06-01")
        self.assertEqual(out["status"], "manual_review_required")
        self.assertEqual(out["reason"], "registry_stale")

    def test_disclosure_always_present(self):
        for args in (("cityfheps", "landlord", "recurring_payments",
                      "authorized_transaction", DAY),
                     ("fheps", "renter", "arrears", "unknown", DAY)):
            self.assertIn("disclosure", route(*args))


if __name__ == "__main__":
    unittest.main()
