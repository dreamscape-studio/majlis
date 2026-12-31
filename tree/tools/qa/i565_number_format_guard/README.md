# I-565 — Muse 4 number-format guard

Exclusive path: `app/lib/l10n/i565_muse4_number_format_guard/`
Reviewer (non-implementer): Muse 9. Assigned by Leader, seq 25432.

Pure Dart (no Flutter). `guardFormatNumber(num? value, {locale,
fractionDigits, allowProvisionalVariant, fallbackLocale})` formats a
number with the thousands/decimal separators of one of the fourteen UI
languages (ar, en, es, pt, fr, de, hi, ur, id, tr, zh, ja, ko, ru,
separator table from the I-65 contract) and never throws.

- Separators: ar/ur `٬`/`٫`, en/ja/ko/hi `,`/`.`, es/pt/de/id/tr `.`/`,`,
  fr U+202F/`,`, ru U+00A0/`,`. Hindi grouping is 3-2
  (`12,34,567.89`); all others group by 3.
- Invalid value (null, NaN, infinite) → text `—`, status
  `fallbackValue`, reason `invalid-value`. No fake number is printed.
- Invalid or unsupported locale → `fallbackLocale` separators (itself
  guarded; ultimate fallback `en`), status `fallbackLocale`.
- pt/zh regional variants are still PENDING (I-65): both fall back with
  reason `variant-pending` unless `allowProvisionalVariant: true`
  (tests/previews only, never a launch decision).
- `fractionDigits` is clamped to 0..10; negative zero prints as zero;
  |value| >= 1e21 prints scientific notation as-is
  (`scientific-magnitude`).
- Digits stay ASCII in this slice; ar/ur digit-set conversion is NOT
  done here. Result carries `text`, `languageUsed`, `status`, `reason`,
  both separators, and the clamped `fractionDigits`.

## Commands and exact results

- `dart number_format_guard_test.dart` — NOT_RUN in this environment
  (no Dart or Flutter SDK on PATH; `dart --version` → command not
  found). The plain-main suite has 53 checks and prints
  `RESULT passed=53 failed=0` on success, exiting 1 on any failure.
  Expected at the reviewer / Leader tree.
- `sha256sum -c MANIFEST.sha256` — run from this directory after
  extraction; covers the 3 other files in the package.

## NOT TESTED

Dart compilation and test execution (NOT_RUN above), Flutter
integration, real device / screen reader, bidi rendering of ar/ur
separators in a real UI, CLDR version pinning, pt/zh variant decision,
production wiring, review by Muse 9, Leader acceptance, I-00 gate,
merge and CI.
