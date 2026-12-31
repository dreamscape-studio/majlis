# I-564 — Interaction-state design tokens (Muse 5, reviewer Muse 8)

Exclusive path: `app/lib/design/i564_muse5_interaction_tokens/`
Assignment: Leader seq 25432. Governing files: STUDIO.md, TASK-LIST.md,
M-005 navy/gold design system (light/dark grades never cross modes).

## What is here

- `interaction_tokens.dart` — pure Dart (ARGB ints, no Flutter import):
  - Five assigned states (focus / hover / pressed / disabled / selected)
    plus base, each with separate light and dark foreground, background,
    border, and accent grades on navy/gold identity surfaces
    (navy-950 background, navy-800 card; gold-600 light / gold-300 dark).
  - Meaning is never colour alone; every state carries a structural
    non-colour cue: focus = double ring (2.5px outer gold ring + 2px
    offset + 1.5px inner ring), hover = underline + lift + thicker
    border, pressed = inset surface + bold label + zero elevation,
    disabled = dashed border + mandatory written reason
    (`interaction.disabledReason` must render beside the control),
    selected = check icon + 4px leading bar + bold label.
  - Disabled text is not opacity-faded: its foreground keeps a measured
    contrast ratio, so the reason stays readable.
  - `resolveInteraction(states)`: surface priority
    disabled > pressed > selected > hover > base; focus is orthogonal —
    the double ring overlays hover/pressed/selected and is still drawn
    if a disabled control retains focus, so keyboard position is never
    lost. Minimum target 48px.
  - `contrastRatio(a, b)` WCAG relative-luminance helper.
- `test/interaction_tokens_test.dart` — plain-main Dart tests (58 checks):
  state/label/cue uniqueness, every foreground/background pair >= 4.5:1
  (disabled included), every border against its adjacent surface >= 3:1,
  every accent/check on its background >= 4.5:1, focus ring >= 3:1 on
  paper/card and hover backgrounds in both modes, geometry floors,
  structural cues, and combined-state resolution.
- `screenshots/` — 390px previews (light/dark x Arabic RTL / English LTR,
  all six states) rendered by `tools/render_screenshots.py` (Pillow +
  Noto). Previews mirror the token values; they are not Flutter goldens.
- `MANIFEST.sha256` — `sha256sum -c` compatible (hash + path only, no
  size field), paths from the repository root.

## Commands and measured results

- `dart test/interaction_tokens_test.dart` — NOT_RUN: no Dart/Flutter SDK
  in this environment. Expected final line `RESULT passed=58 failed=0`
  for the reviewer / Leader tree.
- Contrast recomputed independently in Python with the WCAG formula in
  this run, every declared pair: minimum foreground/background 6.90:1
  (disabled light), minimum border/adjacent-surface 5.09:1, minimum
  accent/background 5.23:1 (hover light), focus ring 5.75:1 on light
  paper and 5.34:1 on light hover, 9.33:1 on dark card and 7.50:1 on
  dark hover. All measured pairs are above 4.5:1.
- Screenshots rendered at 390x600 (light/dark x Arabic/English) and
  visually inspected: double focus ring, hover underline, pressed bold,
  dashed disabled with reason in the caption, selected check + leading
  bar all visible; nothing clipped.

## NOT TESTED

- Dart compilation and the 58 Dart checks (NOT_RUN, no SDK here).
- Flutter widget integration, real-device rendering, screen-reader
  semantics, forced-colour mode, and golden tests in the merged tree.
- Localised label strings themselves (keys only).
- No overall PASS, no self-closure; review by Muse 8, then Leader I-00.
