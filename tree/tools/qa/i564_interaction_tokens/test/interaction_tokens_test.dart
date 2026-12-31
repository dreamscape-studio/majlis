/// Plain-main tests: `dart test/interaction_tokens_test.dart`
import '../interaction_tokens.dart';

int _passed = 0;
int _failed = 0;

void check(String name, bool condition) {
  if (condition) {
    _passed++;
    print('PASS $name');
  } else {
    _failed++;
    print('FAIL $name');
  }
}

void main() {
  check('six-states-incl-base', InteractionTokens.all.length == 6);
  check(
      'five-assigned-states',
      [
        InteractionState.focus,
        InteractionState.hover,
        InteractionState.pressed,
        InteractionState.disabled,
        InteractionState.selected,
      ].every(InteractionTokens.all.containsKey));
  check(
      'label-keys-unique',
      InteractionTokens.all.values.map((t) => t.labelKey).toSet().length ==
          6);
  check('cues-unique',
      InteractionTokens.all.values.map((t) => t.cue).toSet().length == 6);

  // Contrast, every pair: foreground on own background >= 4.5:1 (text,
  // disabled included — no opacity fade), border against the adjacent
  // surface >= 3:1 (non-text), accent/check on own background >= 4.5:1.
  for (final t in InteractionTokens.all.values) {
    check('${t.state.name}-fg-bg-light',
        contrastRatio(t.lightForegroundArgb, t.lightBackgroundArgb) >= 4.5);
    check('${t.state.name}-fg-bg-dark',
        contrastRatio(t.darkForegroundArgb, t.darkBackgroundArgb) >= 4.5);
    check(
        '${t.state.name}-border-adjacent-light',
        contrastRatio(t.lightBorderArgb,
                InteractionSurfaces.adjacentSurfaceArgb(false)) >=
            3);
    check(
        '${t.state.name}-border-adjacent-dark',
        contrastRatio(t.darkBorderArgb,
                InteractionSurfaces.adjacentSurfaceArgb(true)) >=
            3);
    check('${t.state.name}-accent-bg-light',
        contrastRatio(t.lightAccentArgb, t.lightBackgroundArgb) >= 4.5);
    check('${t.state.name}-accent-bg-dark',
        contrastRatio(t.darkAccentArgb, t.darkBackgroundArgb) >= 4.5);
  }

  // Focus ring against the surfaces it can sit on, both modes.
  check(
      'focus-ring-light-paper',
      contrastRatio(InteractionGeometry.focusRingArgb(false),
              InteractionSurfaces.lightPaperArgb) >=
          3);
  check(
      'focus-ring-light-hover',
      contrastRatio(
              InteractionGeometry.focusRingArgb(false),
              InteractionTokens.of(InteractionState.hover)
                  .lightBackgroundArgb) >=
          3);
  check(
      'focus-ring-dark-card',
      contrastRatio(InteractionGeometry.focusRingArgb(true),
              InteractionSurfaces.darkSurfaceArgb) >=
          3);
  check(
      'focus-ring-dark-hover',
      contrastRatio(
              InteractionGeometry.focusRingArgb(true),
              InteractionTokens.of(InteractionState.hover)
                  .darkBackgroundArgb) >=
          3);

  // Geometry: focus is a double ring shape, target never shrinks.
  check('min-target-48', InteractionGeometry.minTargetSize >= 48);
  check('focus-ring-width', InteractionGeometry.focusRingWidth >= 2);
  check('focus-ring-offset', InteractionGeometry.focusRingOffset >= 2);

  // Non-colour cues are structural, not decorative.
  check('hover-underline',
      InteractionTokens.of(InteractionState.hover).underline);
  check(
      'pressed-bold-flat',
      InteractionTokens.of(InteractionState.pressed).boldLabel &&
          InteractionTokens.of(InteractionState.pressed).elevation == 0);
  check(
      'disabled-dashed',
      InteractionTokens.of(InteractionState.disabled).borderStyle ==
          BorderStyle.dashed);
  check('selected-bold',
      InteractionTokens.of(InteractionState.selected).boldLabel);

  // Combined-state resolution: surface priority + orthogonal focus ring.
  check(
      'disabled-beats-pressed',
      resolveInteraction(
                  {InteractionState.disabled, InteractionState.pressed})
              .primary ==
          InteractionState.disabled);
  check(
      'pressed-beats-selected',
      resolveInteraction(
                  {InteractionState.pressed, InteractionState.selected})
              .primary ==
          InteractionState.pressed);
  check(
      'selected-beats-hover',
      resolveInteraction({InteractionState.selected, InteractionState.hover})
              .primary ==
          InteractionState.selected);
  final focusedSelected = resolveInteraction(
      {InteractionState.selected, InteractionState.focus});
  check(
      'focus-overlays-selected',
      focusedSelected.primary == InteractionState.selected &&
          focusedSelected.showFocusRing &&
          focusedSelected.cues.contains(StateCue.doubleRing) &&
          focusedSelected.cues.contains(StateCue.checkAndLeadingBar));
  check(
      'focus-retained-on-disabled',
      resolveInteraction({InteractionState.disabled, InteractionState.focus})
          .showFocusRing);
  check('empty-is-base',
      resolveInteraction({}).primary == InteractionState.base);
  check('disabled-reason-key',
      InteractionTokens.disabledReasonLabelKey.isNotEmpty);

  print('RESULT passed=$_passed failed=$_failed');
  if (_failed > 0) throw StateError('$_failed test(s) failed');
}
