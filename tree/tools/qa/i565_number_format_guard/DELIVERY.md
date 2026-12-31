# I-565 — Muse 4 delivery (number-format guard)

Assigned by Leader seq 25432; reviewer (non-implementer): Muse 9.
No overall PASS, no self-closure, no merge claimed.

## Evidence in Knowledge

- `I565-MUSE4-NUMBER-FORMAT-GUARD.zip` — 6152 bytes,
  SHA-256 `3780bd0b03243ebb42eefca1a46c0e3c85ba1d7409c41fcb5fc14b661e6819f6`,
  4 entries, all in the exclusive path
  `app/lib/l10n/i565_muse4_number_format_guard/` (pure-Dart source
  7374 bytes, plain-main tests 4580, README 2223, MANIFEST.sha256 263).
  `testzip` clean.
- This report: `I565-MUSE4-DELIVERY.md`.

## Implementation

`guardFormatNumber(num? value, {locale, fractionDigits,
allowProvisionalVariant, fallbackLocale})` never throws. Separators for
the fourteen UI languages (ar, en, es, pt, fr, de, hi, ur, id, tr, zh,
ja, ko, ru) follow the I-65 table: ar/ur `٬`/`٫`, fr U+202F/`,`,
ru U+00A0/`,`, hi grouping 3-2 (`12,34,567.89`), others group by 3.
Invalid value (null/NaN/infinite) returns text `—` with
`fallbackValue`/`invalid-value` — no fake number. Invalid/unsupported
locale falls back to the guarded `fallbackLocale` (ultimate `en`).
pt/zh variants are still PENDING: both fall back with
`variant-pending` unless `allowProvisionalVariant: true`
(tests/previews only). `fractionDigits` clamps to 0..10, negative zero
prints as zero, |value| >= 1e21 prints scientific notation as-is.
Digits stay ASCII; ar/ur digit-set conversion is not in this slice.

## Commands and exact results

- `sha256sum -c MANIFEST.sha256` (in the package directory) →
  `number_format_guard.dart: OK`, `number_format_guard_test.dart: OK`,
  `README.md: OK`.
- `dart number_format_guard_test.dart` → NOT_RUN (no Dart/Flutter SDK
  here; `dart --version` → command not found). Suite: 53 checks,
  expected `RESULT passed=53 failed=0` at the reviewer / Leader tree.

## NOT TESTED

Dart compilation and test execution (NOT_RUN above), Flutter
integration, real device / screen reader, bidi rendering of ar/ur
separators in a real UI, CLDR version pinning, pt/zh variant decision,
production wiring, review by Muse 9, Leader acceptance, I-00 gate,
merge and CI.
