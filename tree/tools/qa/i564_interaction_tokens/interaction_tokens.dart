/// I-564 — Majlis interaction-state design tokens (Muse 5, reviewer Muse 8).
///
/// Pure Dart (ARGB ints, no Flutter import) so the token contract can be
/// unit-tested with plain `dart`. The Flutter layer wraps these values in
/// `Color(...)`; components request semantic tokens, never raw colours.
///
/// Identity: navy surfaces + a restrained gold accent. State meaning is
/// never colour alone: every state also carries a non-colour cue (shape,
/// underline, dash, check, or a double focus ring). Light and dark grades
/// never cross modes (M-005 §3.2). Disabled text is NOT opacity-faded
/// below contrast: it keeps a measured foreground, a dashed border, and a
/// mandatory written reason (`reasonLabelKey` must render beside it).
library;

import 'dart:math' as math;

enum InteractionState { base, focus, hover, pressed, disabled, selected }

/// Non-colour cue paired with each state. Colour alone is banned.
enum StateCue {
  none,
  doubleRing, // focus: outer gold ring + offset + inner ring
  underlineAndLift, // hover: underline + elevation, border thickens
  insetAndBold, // pressed: inset surface, bold label, no elevation
  dashedAndReason, // disabled: dashed border + written reason
  checkAndLeadingBar, // selected: check icon + leading bar + bold label
}

enum BorderStyle { solid, dashed }

class InteractionToken {
  const InteractionToken({
    required this.state,
    required this.labelKey,
    required this.cue,
    required this.lightForegroundArgb,
    required this.lightBackgroundArgb,
    required this.lightBorderArgb,
    required this.lightAccentArgb,
    required this.darkForegroundArgb,
    required this.darkBackgroundArgb,
    required this.darkBorderArgb,
    required this.darkAccentArgb,
    required this.borderWidth,
    required this.borderStyle,
    required this.elevation,
    required this.boldLabel,
    required this.underline,
  });

  final InteractionState state;

  /// Localisation key naming the state for assistive tech / visible text.
  final String labelKey;
  final StateCue cue;

  /// Text/icon on the state's own background. Border faces the adjacent
  /// surface (paper in light, navy card in dark). Accent is the check /
  /// ring / leading-bar colour on the state's own background.
  final int lightForegroundArgb;
  final int lightBackgroundArgb;
  final int lightBorderArgb;
  final int lightAccentArgb;
  final int darkForegroundArgb;
  final int darkBackgroundArgb;
  final int darkBorderArgb;
  final int darkAccentArgb;

  final double borderWidth;
  final BorderStyle borderStyle;
  final double elevation;
  final bool boldLabel;
  final bool underline;

  int foregroundArgb(bool dark) =>
      dark ? darkForegroundArgb : lightForegroundArgb;
  int backgroundArgb(bool dark) =>
      dark ? darkBackgroundArgb : lightBackgroundArgb;
  int borderArgb(bool dark) => dark ? darkBorderArgb : lightBorderArgb;
  int accentArgb(bool dark) => dark ? darkAccentArgb : lightAccentArgb;
}

/// Declared surfaces and identity accents (M-005 navy/gold palette).
abstract final class InteractionSurfaces {
  static const int lightSurfaceArgb = 0xFFFFFFFF;
  static const int lightPaperArgb = 0xFFF7F8FA;
  static const int darkSurfaceArgb = 0xFF12233D; // navy-800 card
  static const int darkPaperArgb = 0xFF0A1628; // navy-950 background

  /// Gold accent: light gold-600, dark gold-300.
  static const int lightAccentArgb = 0xFF7A5E0E;
  static const int darkAccentArgb = 0xFFE3C565;

  static int adjacentSurfaceArgb(bool dark) =>
      dark ? darkSurfaceArgb : lightPaperArgb;
}

/// Shared geometry. Focus is a shape, not just a colour: a 2.5px outer
/// gold ring, a 2px offset gap, and a 1.5px inner ring, so it stays
/// visible on any state background and in forced-colour modes.
abstract final class InteractionGeometry {
  static const double minTargetSize = 48;
  static const double cornerRadius = 12;
  static const double focusRingWidth = 2.5;
  static const double focusRingOffset = 2;
  static const double focusInnerRingWidth = 1.5;
  static const double underlineThickness = 2;
  static const double underlineOffset = 3;
  static const double selectedLeadingBarWidth = 4;
  static const double disabledDashLength = 6;
  static const double disabledDashGap = 4;

  /// Inner focus ring: white in light, navy-950 in dark, separating the
  /// gold ring from the component edge.
  static int focusInnerRingArgb(bool dark) =>
      dark ? InteractionSurfaces.darkPaperArgb : 0xFFFFFFFF;
  static int focusRingArgb(bool dark) =>
      dark ? InteractionSurfaces.darkAccentArgb
          : InteractionSurfaces.lightAccentArgb;
}

abstract final class InteractionTokens {
  static const Map<InteractionState, InteractionToken> all = {
    InteractionState.base: InteractionToken(
      state: InteractionState.base,
      labelKey: 'interaction.base',
      cue: StateCue.none,
      lightForegroundArgb: 0xFF14213A,
      lightBackgroundArgb: 0xFFFFFFFF,
      lightBorderArgb: 0xFF5F6B7D,
      lightAccentArgb: 0xFF7A5E0E,
      darkForegroundArgb: 0xFFEDF2F8,
      darkBackgroundArgb: 0xFF12233D,
      darkBorderArgb: 0xFF93A7C0,
      darkAccentArgb: 0xFFE3C565,
      borderWidth: 1.5,
      borderStyle: BorderStyle.solid,
      elevation: 0,
      boldLabel: false,
      underline: false,
    ),
    InteractionState.focus: InteractionToken(
      state: InteractionState.focus,
      labelKey: 'interaction.focus',
      cue: StateCue.doubleRing,
      lightForegroundArgb: 0xFF14213A,
      lightBackgroundArgb: 0xFFFFFFFF,
      lightBorderArgb: 0xFF7A5E0E,
      lightAccentArgb: 0xFF7A5E0E,
      darkForegroundArgb: 0xFFEDF2F8,
      darkBackgroundArgb: 0xFF12233D,
      darkBorderArgb: 0xFFE3C565,
      darkAccentArgb: 0xFFE3C565,
      borderWidth: 1.5,
      borderStyle: BorderStyle.solid,
      elevation: 0,
      boldLabel: false,
      underline: false,
    ),
    InteractionState.hover: InteractionToken(
      state: InteractionState.hover,
      labelKey: 'interaction.hover',
      cue: StateCue.underlineAndLift,
      lightForegroundArgb: 0xFF14213A,
      lightBackgroundArgb: 0xFFEAF0FA,
      lightBorderArgb: 0xFF175CD3,
      lightAccentArgb: 0xFF175CD3,
      darkForegroundArgb: 0xFFEDF2F8,
      darkBackgroundArgb: 0xFF1B3357,
      darkBorderArgb: 0xFF7FB3F7,
      darkAccentArgb: 0xFF7FB3F7,
      borderWidth: 2,
      borderStyle: BorderStyle.solid,
      elevation: 2,
      boldLabel: false,
      underline: true,
    ),
    InteractionState.pressed: InteractionToken(
      state: InteractionState.pressed,
      labelKey: 'interaction.pressed',
      cue: StateCue.insetAndBold,
      lightForegroundArgb: 0xFF0F1F3A,
      lightBackgroundArgb: 0xFFD6E2F5,
      lightBorderArgb: 0xFF12233D,
      lightAccentArgb: 0xFF12233D,
      darkForegroundArgb: 0xFFFFFFFF,
      darkBackgroundArgb: 0xFF24406B,
      darkBorderArgb: 0xFFE3C565,
      darkAccentArgb: 0xFFE3C565,
      borderWidth: 2,
      borderStyle: BorderStyle.solid,
      elevation: 0,
      boldLabel: true,
      underline: false,
    ),
    InteractionState.disabled: InteractionToken(
      state: InteractionState.disabled,
      labelKey: 'interaction.disabled',
      cue: StateCue.dashedAndReason,
      lightForegroundArgb: 0xFF43536B,
      lightBackgroundArgb: 0xFFEEF1F5,
      lightBorderArgb: 0xFF5F6B7D,
      lightAccentArgb: 0xFF43536B,
      darkForegroundArgb: 0xFFB4C2D6,
      darkBackgroundArgb: 0xFF162A47,
      darkBorderArgb: 0xFF93A7C0,
      darkAccentArgb: 0xFFB4C2D6,
      borderWidth: 1.5,
      borderStyle: BorderStyle.dashed,
      elevation: 0,
      boldLabel: false,
      underline: false,
    ),
    InteractionState.selected: InteractionToken(
      state: InteractionState.selected,
      labelKey: 'interaction.selected',
      cue: StateCue.checkAndLeadingBar,
      lightForegroundArgb: 0xFFFFFFFF,
      lightBackgroundArgb: 0xFF12233D,
      lightBorderArgb: 0xFF7A5E0E,
      lightAccentArgb: 0xFFE3C565,
      darkForegroundArgb: 0xFF0A1628,
      darkBackgroundArgb: 0xFFE3C565,
      darkBorderArgb: 0xFFE3C565,
      darkAccentArgb: 0xFF0A1628,
      borderWidth: 2,
      borderStyle: BorderStyle.solid,
      elevation: 0,
      boldLabel: true,
      underline: false,
    ),
  };

  static InteractionToken of(InteractionState state) => all[state]!;

  /// Disabled always needs a written reason next to the control.
  static const String disabledReasonLabelKey = 'interaction.disabledReason';
}

class EffectiveInteraction {
  const EffectiveInteraction({
    required this.primary,
    required this.token,
    required this.showFocusRing,
    required this.cues,
  });

  final InteractionState primary;
  final InteractionToken token;

  /// Focus ring is orthogonal: it overlays hover/pressed/selected and is
  /// still drawn if a disabled control somehow retains focus, so keyboard
  /// position is never lost.
  final bool showFocusRing;
  final Set<StateCue> cues;
}

/// Resolve combined states. Priority for the surface token:
/// disabled > pressed > selected > hover > base. Focus never replaces the
/// surface; it adds the double ring on top.
EffectiveInteraction resolveInteraction(Set<InteractionState> states) {
  final primary = states.contains(InteractionState.disabled)
      ? InteractionState.disabled
      : states.contains(InteractionState.pressed)
          ? InteractionState.pressed
          : states.contains(InteractionState.selected)
              ? InteractionState.selected
              : states.contains(InteractionState.hover)
                  ? InteractionState.hover
                  : InteractionState.base;
  final token = InteractionTokens.of(primary);
  final focused = states.contains(InteractionState.focus);
  return EffectiveInteraction(
    primary: primary,
    token: token,
    showFocusRing: focused,
    cues: {
      if (token.cue != StateCue.none) token.cue,
      if (focused) StateCue.doubleRing,
    },
  );
}

/// WCAG relative-luminance contrast ratio between two ARGB colours.
double contrastRatio(int aArgb, int bArgb) {
  double luminance(int argb) {
    double channel(int shift) {
      final c = ((argb >> shift) & 0xFF) / 255.0;
      return c <= 0.03928
          ? c / 12.92
          : math.pow((c + 0.055) / 1.055, 2.4).toDouble();
    }

    return 0.2126 * channel(16) + 0.7152 * channel(8) + 0.0722 * channel(0);
  }

  final la = luminance(aArgb);
  final lb = luminance(bArgb);
  final hi = math.max(la, lb);
  final lo = math.min(la, lb);
  return (hi + 0.05) / (lo + 0.05);
}
