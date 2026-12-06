# contynuity. — Agency Connection Registry

**An open registry of which administrative function handles which housing assistance problem in New York City — and through which official channel.**

Most government directories are organized by agency. This one is organized by the **function a person needs performed**, because people navigating housing assistance do not know, and should not have to learn, the difference between an HRA processing unit, a DHS housing specialist and a contracted service provider just to get an answer.

**Author:** Tina White · **Version:** 0.2.1 · **Scope:** CityFHEPS and FHEPS, New York City

---

## The problem

A rental assistance payment can be **recorded as issued while the intended recipient records that it never arrived.**

When that happens, three people hold three versions of one event. The agency's portal says the money went out. The landlord's bank record says it did not arrive. The resident — who is being told they owe rent the subsidy was supposed to cover — holds nothing that any institution will accept.

No participant in that transaction has a record the others can check. That is not a disagreement between people. It is an absence of shared infrastructure, and it produces conflict between parties whose interests were never actually opposed.

**Tina White has worked in New York real estate for nearly two decades, on both sides of this transaction.** The landlord who never got paid and the tenant who never got credit are usually described as adversaries. In most of these cases they are both waiting on the same missing piece of information, and neither can prove what happened.

## What this is, in five lines

1. A map from a problem to the office that can actually resolve it.
2. Built from published government sources. Every entry cites its source.
3. Organized by what you need done, not by which agency does it.
4. No personal data in any field — the format has nowhere to put a name, address or case number.
5. It routes people **to** official channels. It never replaces them, and it gives no legal advice.

## Why now

On 22 September 2026, DSS told the New York City Council that landlords still navigate **at least two separate systems** and "cannot yet see inspection status, paperwork status and payments in one place." The agency could not say when a unified portal would be ready, only that enhancements were coming from the first quarter of 2027. Four companion bills on inspections, lease-up reporting, response times and payment timing were heard the same day and remain in committee.

The city has documented the gap and named the requirements. **The registry below is a first component of closing it:** a machine-readable map from a problem to the channel that can resolve it, so a record of what happened can be routed somewhere instead of staying with the person it happened to.

---

## Run locally

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python src/router.py cityfheps landlord recurring_payments authorized_transaction --as-of 2026-12-04
```

The router returns official destinations, not live case status or eligibility. Explicit context is required for sensitive routes. **Unknown or unsupported inputs fail closed.** No credentials, personal records or network requests are required — it runs entirely offline. The caller must establish authorization outside the router.

## Repository contents

| Path | What it is |
|---|---|
| `data/agency-connection-registry.json` | The registry: 22 connections, 14 problem categories, 2 programmes, 19 cited sources |
| `data/agency-connection-registry.csv` | The same connections as a flat table, for a spreadsheet |
| `data/routing-rules.json` | 24 rules mapping programme + problem + role + context to connections |
| `schema/agency-connection-registry.schema.json` | The field contract for a registry entry |
| `schema/administrative-event.schema.json` | The format for one entry in a portable administrative record |
| `schema/housing-passport.schema.json` | Envelope for a complete record |
| `src/router.py` | Deterministic, offline routing reference implementation |
| `tests/test_registry.py` | Offline validation and safety regression tests |
| `examples/payment-discrepancy-record.json` | One worked example of the record format, fictional data |
| `docs/design-decisions.md` | Why it is organized by function, what the verification levels mean, what it refuses to do |
| `docs/source-register.md` | Every source in one table, and how to audit any entry against it |

---

## The record format

Beyond the registry, this repository contains an open format for a **portable administrative record** — a history of a housing transaction that the resident holds and controls.

The format's defining rule is that it **never resolves a disagreement silently**. When an agency records a payment as issued and a landlord records non-receipt, both claims are stored side by side, each marked as a claim rather than a fact, and the record is permitted to state that the available evidence is insufficient to determine what happened.

- **Statuses are honest:** `unverified`, `single_source`, `corroborated`, `disputed`, `resolved`.
- **A machine may never mark something resolved.** The schema requires a named human reviewer whose role is not `system`. This is enforced in the schema, not just in policy.
- **A contradiction is preserved, not overwritten.** A correction is a new entry that references the one it supersedes.
- **An acknowledgment is not an answer.** Receiving a reference number is recorded as acknowledgment; it never updates the status of the underlying issue.

**Important limitation:** the event schemas *describe* permissions. They **do not enforce access control.** Any deployment must implement authorization separately, and this repository should not be mistaken for a system that is secure by construction.

---

## Verification levels

Every entry carries one of two levels. **Nothing in this repository is presented as operationally tested.**

- **`published_source_verified`** — the function and channel appear in an official published government source, cited in `source_refs`. The channel has not been contacted to confirm it, and no case has been run through it.
- **`unverified`** — compiled from a secondary description and requiring confirmation against the official source before use.

**No agency has authorized access to nonpublic records, and this registry does not claim any.** It records public channels only.

Every entry also carries `operational_testing: not_tested` — the honest-limits claim is per record, not only a paragraph here.

## What this deliberately does not do

- It does **not** provide case status, eligibility determinations, or legal advice.
- It does **not** store personal data. There is no field for a name, a case number or an address.
- It does **not** tell anyone what they are entitled to, or when a deadline falls.
- It does **not** replace an official channel. It routes *to* one and records that the routing happened.
- It does **not** submit anything on anyone's behalf. There is no automated submission.

## Maintenance

Source freshness is enforced by the router at 90 days. An entry not reverified within that window is refused rather than routed on. Corrections go through an issue and are recorded in `CHANGELOG.md` against the cited source.

**Next review due: 2027-03-04.**

## Using it

Every channel a landlord can use for a payment problem:

```bash
jq '.connections[] | select(.applicable_roles[]=="landlord") | select(.problem_categories[]=="recurring_payments") | {registry_id, function, responsible_channel}' data/agency-connection-registry.json
```

## Status and honest limitations

**What exists:** a cited registry of 22 administrative channels, an open record format with schema-enforced human review, a deterministic router with 24 rules and a test suite, and a synthetic worked example.

**What does not exist:** no private agency authorization, no live API integration, no automated submission, no security audit, no community pilot, and no real transactions run through any of it. Published-source verification is not operational testing.

**Do not use this for legal deadlines or eligibility determinations.**

## Claims against the three questions Mozilla asks

- **Agency** — no automated process may mark a dispute resolved; the format requires a named human reviewer. Enforced in the schema.
- **Commons** — the registry, the record format and the envelope are published under open licences. A landlord's software, a nonprofit's case system or a city portal can implement them without adopting any platform.
- **Economic conditions** — not claimed. This is a coordination and evidence layer, not a market intervention.

## License

- **Data and documentation** (`data/`, `docs/`, this file): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — reuse freely, cite the source.
- **Schema and code** (`schema/`, `src/`): [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0).

If the value of this registry depended on other people not having it, it would not be worth publishing.

## Contributing

If you work at one of the agencies listed here, or you have been through this process yourself, **a correction is more valuable than an addition.** Open an issue with the official source.

---

*contynuity. — Human-centered infrastructure. An independent research project by Tina White.*
