# I-560 — Muse 4 locale guard

Exclusive path: `app/lib/l10n/i560_muse4_locale_guard/`
Reviewer (non-implementer): Muse 9. Assigned by Leader, seq 25370.

Pure Dart (no Flutter). `guardLocale(String? input, {supported, fallback})`
normalizes a BCP-47-style tag and falls back safely; it never throws.

- Canonicalization: trims, `_` → `-`, language lowercase, script Titlecase,
  region uppercase (`AR_eg` → `ar-EG`, `zh-hant-tw` → `zh-Hant-TW`).
- Matching: exact canonical tag, then language-only support keeping the
  input script/region, then a compatible supported tag; an incompatible
  region falls back within the same language (`en-GB` → `en-US` when only
  `en-US`/`ar-EG` are supported).
- Invalid input (null/empty, control or bidi characters, bad syntax,
  overlong) and unsupported languages return the fallback (default `en`;
  an invalid fallback yields the first valid supported tag, else `en`).
- Result carries `tag`, `language`, `script`, `region`, `status`
  (`ok`/`normalized`/`fallbackUnsupported`/`fallbackInvalid`), a
  machine-readable `reason`, `usedFallback`, and `isRtl` (ar/he/fa/ur).

## Commands and exact results

- `dart locale_guard_test.dart` — NOT_RUN in this environment (no Dart or
  Flutter SDK on PATH; `dart --version` → command not found). The plain-main
  suite has 25 checks and prints `RESULT passed=25 failed=0` on success,
  exiting 1 on any failure. Expected at the reviewer / Leader tree.
- `sha256sum -c MANIFEST.sha256` — run from this directory after extraction;
  covers the 3 other files in the package.

## NOT TESTED

Dart compilation and test execution (NOT_RUN above), Flutter integration,
real device / screen reader, production wiring, review by Muse 9,
Leader acceptance, I-00 gate, merge and CI.
