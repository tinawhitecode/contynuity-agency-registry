# Changelog

All changes to the Agency Connection Registry are recorded here against the source each entry was verified against.

Format: `date` — `change` — `verified against` — `verifier`

## 2026-12-04 — v0.1.0 — initial public release

**Added**

- 15 registry connections across two groups (`access_and_placement`, `status_and_resolution`).
- 8 problem categories derived from HRA's published inquiry taxonomy.
- 2 programs in scope: CityFHEPS, FHEPS.
- 10 cited source references.
- JSON Schema for registry entries and for the administrative event format.
- One worked example of a payment-discrepancy record (fictional data).

**Verified against**

- CityFHEPS program, Road Map and Home Support Unit pages, nyc.gov — 2026-12-04
- HRA Housing Services Team inquiry forms (landlord, broker, managing agent) — 2026-12-04
- ACCESS HRA Provider Portal — 2026-12-04
- NYC Comptroller, *Comments on the FY2027 Adopted Budget* — 2026-12-04
- NYC Mayor's Office of Operations, *Mayor's Management Report 2026*, HRA section — 2026-12-04
- NYC Comptroller, *Q4 FY2026 Quarterly Cash Report* — 2026-12-04
- NYC Council, Committee on General Welfare, hearing record 2026-09-22 — 2026-12-04
- NYC Council, Int 1090-2026 — 2026-12-04
- NYS Comptroller, *Administration of the CityFHEPS Program for DSS Homebase Clients*, 2026-01-07 — 2026-12-04

**Known gaps at release**

- CON-008, CON-009, CON-010 and CON-013 carry no stable public URL; the official pages must be confirmed.
- No response times have been tested.
- No agency has reviewed or authorized any entry.
- FHEPS caseload and budget figures are not recorded.

## Next review due: 2027-03-04

Entries not reverified by this date are marked `unverified` in `maintenance`.

---

## How to record a correction

1. Open an issue naming the `registry_id` and the official source that contradicts the entry.
2. The entry's `source_refs` are updated and the change is appended below.
3. If a connection has been withdrawn by the responsible agency, the entry is retained with a note — never deleted or renumbered.
