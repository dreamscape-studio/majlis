# Majlis documentation 1.2.0

Date: 2026-12-31. Lane: Q49 docs refresh (exclusive docs paths).
Every number below was re-measured this run against the tree at
git HEAD 749b626; the method is named per row. No estimated or
carried-over pass counts. The earlier Q45 docs-v120 patch is
invalid past a430c3b and was not reused.

## Version facts

- Documentation version: 1.2.0 (this update).
- App version in tree/app/pubspec.yaml, measured this run: 1.0.0+1.
  The app version was not bumped by this lane; that is a Leader
  merge decision. Publishing remains blocked on Nero + Nour
  approval, price/payment route, and installer signing.

## i18n state (measured, not pending)

- This document measures the live tree: 188 ARB keys per locale
  across 14 locales (2632 key entries total).
- Locale wiring landed 2026-12-31: device language when it is one
  of the 14 launch locales (ar/fa/ur full RTL), otherwise English.
- Catalog presence and wiring do not by themselves prove every
  screen body string is localized; full screen-body catalog
  consumption is NOT DONE YET and was not measured here.
- check_docs_v120.py reads the live tree, so any later catalog or
  tree change makes these numbers FAIL until regenerated — by
  design.

## Measured numbers

| Fact | Value | Method this run |
|---|---|---|
| Tree files | 1605 | build_facts.py measure() on live tree |
| BUILD-FACTS fingerprint | d7df4693d389faeb1e78bb3f45912ed86c3505362acc0faefa57261bff10386d | build_facts.py measure() on live tree |
| Dart lib files | 62 | BUILD-FACTS dart_lib |
| Dart test files | 41 | BUILD-FACTS dart_test |
| ARB locales | 14 | BUILD-FACTS arb_locales |
| ARB keys per locale | 188 (2632 total) | JSON key count, @-metadata excluded, all 14 files |
| QA slices | 193 | BUILD-FACTS qa_slices |
| Relay TypeScript source files | 7 | BUILD-FACTS relay_ts |
| Tree docs | 15 markdown files | BUILD-FACTS docs_md |
| Root docs | 10 markdown files | directory count |
| App test declarations | 275 in 38 files | test/testWidgets count under tree/app/test |
| Relay test declarations | 71 in 8 files | test/it count under tree/relay |
| Connectors test declarations | 35 in 6 files | test/it count under tree/connectors |
| E2EE test declarations | 14 in 2 files | test/it count under tree/e2ee |
| Core-rust test declarations | 37 in 2 files | #[test] count under tree/core-rust |
| Total test declarations above | 432 | sum of the 5 rows above |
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
- Q49 refresh (2026-12-31): numbers re-measured at 749b626 after
  the Q45 patch went stale past a430c3b; live tree/BUILD-FACTS.md
  already matched the live tree, so no BUILD-FACTS or SBOM
  regeneration was needed or done in this docs-only lane.
- Root docs measure 10 (2026-12-31).

## NOT TESTED / NOT_RUN

- Test pass counts for every suite: NOT_RUN in this lane (no
  flutter/dart/node/cargo suite execution claimed).
- Real devices 0/5, iOS/macOS behaviour, native audio: NOT TESTED.
- App version bump to 1.2.0, publishing, signing: NOT DONE YET,
  owner Leader/Nero + Nour approval.
