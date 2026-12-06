# Source register

Every entry in the registry cites at least one source. This page lists them in one place, so the changelog can cite additions properly and so a reader can audit any entry without opening the JSON.

**Rule:** an entry with no citation does not ship. If a channel cannot be traced to an official published source, it is marked `unverified` and named in `maintenance.known_gaps`.

---

## Register of sources

| ID | Publisher | Document | Date | Type |
|---|---|---|---|---|
| SRC-001 | New York City Government (HRA) | CityFHEPS program and Road Map pages | — | Official agency page |
| SRC-002 | HRA | Housing Services Team inquiry forms: landlord, broker, managing agent; Rental Assistance Call Center | — | Official agency form |
| SRC-003 | DSS / HRA | ACCESS HRA Provider Portal and provider enrollment resources | — | Official agency portal |
| SRC-004 | NYC Comptroller | Comments on New York City's Fiscal Year 2027 Adopted Budget | 2026 | Oversight report |
| SRC-005 | NYC Mayor's Office of Operations | Mayor's Management Report 2026, HRA section | 2026-09 | Official agency report |
| SRC-006 | NYC Comptroller | Q4 FY2026 Quarterly Cash Report | 2026-09 | Oversight report |
| SRC-007 | HRA | Housing Services Team inquiry form issue taxonomy | — | Official agency form |
| SRC-008 | NYC Council, Committee on General Welfare | Hearing record: CityFHEPS operational bills and landlord portal testimony | 2026-09-22 | Legislative hearing |
| SRC-009 | NYC Council | Int 1090-2026, A landlord portal for rental assistance programs | 2026 | Proposed legislation |
| SRC-010 | NYS Office of the State Comptroller | Administration of the CityFHEPS Program for DSS Homebase Clients | 2026-01-07 | Audit |

Sources `SRC-011` and above are added as connections are added. Each new source is recorded here in the same session it is cited.

---

## How to verify an entry

1. Open `data/agency-connection-registry.json`.
2. Read the entry's `source_refs` field — the SRC ids it rests on.
3. Find those ids in the table above.
4. Open the publisher's document and confirm the function and channel are stated there.
5. Confirm the entry's `verification_level` matches what you actually found.

If step 5 fails, open an issue. The level is the part most likely to be wrong and the part that matters most.

---

## What a `published_source_verified` entry does and does not mean

**It means:** the function and the responsible channel appear in the cited published source, on the date recorded.

**It does not mean:** that the channel answers, that it answers quickly, that it is the correct route for a specific case, that anyone has been authorized to use it, or that anyone at the agency has reviewed this registry.

An entry promoted to `published_source_verified` is a statement about a document. It is not a statement about the office.
