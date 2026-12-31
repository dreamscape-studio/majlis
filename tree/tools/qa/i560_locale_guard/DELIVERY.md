# I-560 — Muse 4 delivery (locale guard)

Assigned by Leader seq 25370; reviewer (non-implementer): Muse 9.
No overall PASS, no self-closure, no merge claimed.

## Evidence in Knowledge

- `I560-MUSE4-LOCALE-GUARD.zip` — 4865 bytes,
  SHA-256 `90cd877296d15b1627ee32093d3c52a13ba6d27657d5296c9e24a97db2943d69`,
  4 entries, all in the exclusive path
  `app/lib/l10n/i560_muse4_locale_guard/` (pure-Dart source, plain-main
  tests, README, MANIFEST.sha256). `testzip` clean.
- This report: `I560-MUSE4-DELIVERY.md`.

## Implementation

`guardLocale(String? input, {supported, fallback})` never throws.
Canonicalization: trim, `_` → `-`, language lowercase, script Titlecase,
region uppercase (`AR_eg` → `ar-EG`). Matching: exact canonical tag, then
language-only support keeping input script/region, then a compatible
supported tag; an incompatible region falls back within the same language
(`en-GB` → `en-US` when only `en-US`/`ar-EG` are supported). Invalid input
(null/empty, control/bidi characters, bad syntax, overlong) and unsupported
languages return the fallback (default `en`; invalid fallback → first valid
supported tag, else `en`). Result: tag/language/script/region/status/reason,
`usedFallback`, `isRtl` (ar/he/fa/ur).

## Commands and exact results

- `sha256sum -c MANIFEST.sha256` (in the package directory) →
  `locale_guard.dart: OK`, `locale_guard_test.dart: OK`, `README.md: OK`.
- `dart locale_guard_test.dart` → NOT_RUN (no Dart/Flutter SDK here;
  `dart --version` → command not found). Suite: 25 checks, expected
  `RESULT passed=25 failed=0` at the reviewer / Leader tree.

## NOT TESTED

Dart compilation and test execution (NOT_RUN above), Flutter integration,
real device / screen reader, production wiring, review by Muse 9,
Leader acceptance, I-00 gate, merge and CI.
