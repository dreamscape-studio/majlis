# I-556 — Status design tokens (Muse 5, reviewer Muse 8)

Exclusive path: `app/lib/design/i556_muse5_status_tokens/`
Assignment: Leader seq 25352. Governing files: STUDIO.md,
IMPLEMENTATION-LANES.md, M-005 navy/gold design system, M-008 §4.1
(14 UI languages: ar, en, es, pt, fr, de, hi, ur, id, tr, zh, ja, ko, ru;
RTL ar/ur).

## What is here

- `status_tokens.dart` — pure Dart (ARGB ints, no Flutter import):
  - Four semantic status tokens (info / warning / error / success) with
    separate light and dark foreground grades from M-005 §3.2. Grades
    never cross modes; semantic colour is text/icon/border on the
    declared surfaces, never a fill.
  - Navy identity surfaces (navy-950 background, navy-800 card) and a
    restrained gold accent (gold-600 light / gold-300 dark) reserved for
    the focus ring and leading rule. Warning amber is distinct from gold.
  - Meaning is never colour alone: each token carries a distinct icon
    shape (circle / triangle / octagon / check-circle) and a localised
    `labelKey` that must render next to the icon.
  - `resolveStatusLayout(textScale, availableWidth, localeCode)`:
    font size follows the user's text scale uncapped; padding/gap/icon
    grow sub-linearly and cap; layout stacks (icon+label row, message
    full-width below) at scale >= 1.3 or width < 320; text always wraps
    with no line cap and no ellipsis; line-height factor per script
    group (ar/ur 1.7, hi 1.6, zh/ja/ko 1.5, others 1.45) so scaled text
    in all 14 languages is not clipped. Invalid scale/width fall back
    to 1.0 / 390 instead of crashing.
  - `contrastRatio(a, b)` WCAG relative-luminance helper.
- `test/status_tokens_test.dart` — plain-main Dart tests (34 checks):
  token/label/icon uniqueness, every foreground >= 4.5:1 on both
  declared surfaces of its mode, gold focus >= 3:1, warning != gold,
  14 locales with RTL ar/ur only, line-height ordering, 200% scaling
  behaviour, stacking, wrap/no-ellipsis, invalid-input fallback.
- `screenshots/` — 390px previews (light/dark x 100%/200%, Arabic RTL
  and English LTR) rendered by `tools/render_screenshots.py` (Pillow +
  Noto). Previews mirror the token values; they are not Flutter goldens.
- `MANIFEST.sha256` — hashes and sizes of every other entry.

## Commands and measured results

- `dart test/status_tokens_test.dart` — NOT_RUN: no Dart/Flutter SDK in
  this environment. Expected final line `RESULT passed=34 failed=0`
  for the reviewer / Leader tree.
- Contrast values recomputed independently in Python with the WCAG
  formula in this run: minimum light foreground ratio 4.79:1 (warning on
  paper), minimum dark ratio 6.88:1 (error on navy-800); all 16
  foreground/surface pairs >= 4.5:1; gold focus 6.11/5.75 light,
  10.74/9.33 dark.
- Screenshots rendered and visually inspected at 390px width:
  light-100 (390x356), dark-100 (390x383), light-200 Arabic RTL
  (390x819), dark-200 (390x728). Text wraps, nothing clipped.

## NOT TESTED

- Dart compilation and the 34 Dart checks (NOT_RUN, no SDK here).
- Flutter widget integration, real-device rendering, screen-reader
  semantics, and golden tests in the merged tree.
- Localised label strings themselves (keys only; catalog is I-03's lane).
- No overall PASS, no self-closure; review by Muse 8, then Leader I-00.
