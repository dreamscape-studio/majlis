# Majlis documentation 1.2.0

Date: 2026-12-30. Lane: lane-docs2 (exclusive). Every number below
was measured this run against the tree at git HEAD 58f5dec; the
method is named per row. No estimated or carried-over pass counts.

## Version facts

- Documentation version: 1.2.0 (this update).
- App version in tree/app/pubspec.yaml, measured this run: 1.0.0+1.
  The app version was not bumped by this lane; that is a Leader
  merge decision. Publishing remains blocked on Nero + Nour
  approval, price/payment route, and installer signing.

## Pending i18n merge (explicit conflict, not resolved here)

- This document measures the live tree: 50 ARB keys per locale and
  the Arabic-first default stated in README.
- lane-i18n (accepted, not yet merged) raises the catalog to 57 keys
  per locale and changes the default language to English. Whether
  that default change is in scope is a Leader/Nero decision.
- Merge order: lane-i18n first, then regenerate BUILD-FACTS and
  SBOM, then re-run this lane's numbers. check_docs_v120.py reads
  the live tree, so it will FAIL on the 50-key numbers the moment
  lane-i18n lands until these docs are regenerated — by design.

## Measured numbers

| Fact | Value | Method this run |
|---|---|---|
| Tree files | 1559 | build_facts.py measure() on live tree; mirror regenerated |
| BUILD-FACTS fingerprint | c6a1adb835b182271bf53f13a78b3db9df06ae2faf6ff8c85ac676baae3afbfc | build_facts.py measure() on live tree |
| Dart lib files | 42 | BUILD-FACTS dart_lib |
| Dart test files | 24 | BUILD-FACTS dart_test |
| ARB locales | 14 | BUILD-FACTS arb_locales |
| ARB keys per locale | 50 (700 total) | JSON key count, @-metadata excluded, all 14 files |
| QA slices | 193 | BUILD-FACTS qa_slices |
| Relay TypeScript source files | 7 | BUILD-FACTS relay_ts |
| Tree docs | 15 markdown files | BUILD-FACTS docs_md |
| Root docs | 9 markdown files | directory count |
| App test declarations | 197 in 22 files | test/testWidgets count under tree/app/test |
| Relay test declarations | 71 in 8 files | test/it count under tree/relay |
| Connectors test declarations | 35 in 6 files | test/it count under tree/connectors |
| E2EE test declarations | 14 in 2 files | test/it count under tree/e2ee |
| Core-rust test declarations | 37 in 2 files | #[test] count under tree/core-rust |
| Total test declarations above | 354 | sum of the 5 rows above |
| Platform folders present | linux/, web/ (2) | directory listing of tree/app |
| Real devices tested | 0/5 | BUILD-FACTS NOT TESTED line |
| Feature scope denominator | 279, inside 256 | docs/FEATURE-CENSUS.md + README scope line |
| Agents addable denominator | 126, addable 107 | docs/AGENT-CENSUS.md + README scope line |

## Corrections in 1.2.0

- Removed the stale hand-written pass claims "app suite 142/142"
  and "E2EE envelope 12/12" from README: this lane did not run the
  suites, so pass counts are NOT_RUN here and only measured test
  declarations are stated. Earlier records (MERGE-QUEUE) report
  different pass counts, which is exactly why hand-written counts
  were removed.
- README now carries the measured table summary and points here.
- tree/BUILD-FACTS.md mirror regenerated from the live tree this
  run (fix 2026-12-30): the live file was stale after the Q2 SBOM
  commit and the he2/saves merge. Leader copies the regenerated
  mirror (or regenerates) at merge and regenerates SBOM, whose
  sources include the BUILD-FACTS fingerprint.
- Root docs measure 9 after merge (2026-12-31).

## NOT TESTED / NOT_RUN

- Test pass counts for every suite: NOT_RUN in this lane (no
  flutter/dart/node/cargo suite execution claimed).
- Real devices 0/5, iOS/macOS behaviour, native audio: NOT TESTED.
- App version bump to 1.2.0, publishing, signing: NOT DONE YET,
  owner Leader/Nero + Nour approval.
