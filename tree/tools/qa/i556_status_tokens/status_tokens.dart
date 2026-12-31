/// I-556 — Majlis status design tokens (Muse 5, reviewer Muse 8).
///
/// Pure Dart (ARGB ints, no Flutter import) so the token contract can be
/// unit-tested with plain `dart`. The Flutter layer wraps these values in
/// `Color(...)`; components request semantic tokens, never raw colours.
///
/// Identity: navy surfaces + a restrained gold accent (focus ring and the
/// leading rule). Status meaning is never colour alone: every token also
/// carries an icon shape and a localised label key. Semantic foregrounds
/// are text/icon/border colours on the declared surfaces only — they are
/// not fill colours. Light and dark grades never cross modes (M-005 §3.2).
library;

import 'dart:math' as math;

enum StatusKind { info, warning, error, success }

/// Non-colour cue paired with each status.
enum StatusIconShape { circle, triangle, octagon, checkCircle }

class StatusToken {
  const StatusToken({
    required this.kind,
    required this.labelKey,
    required this.iconShape,
    required this.lightForegroundArgb,
    required this.darkForegroundArgb,
  });

  final StatusKind kind;

  /// Localisation key for the visible status label (e.g. `status.info`).
  /// The label must be rendered next to the icon; colour alone is banned.
  final String labelKey;
  final StatusIconShape iconShape;

  /// Text/icon/border on light surfaces (surface/paper). Never on navy.
  final int lightForegroundArgb;

  /// Text/icon/border on navy surfaces. Never on light surfaces.
  final int darkForegroundArgb;
}

/// Declared surfaces and identity accents (M-005 navy/gold palette).
abstract final class StatusSurfaces {
  static const int lightSurfaceArgb = 0xFFFFFFFF;
  static const int lightPaperArgb = 0xFFF7F8FA;
  static const int darkSurfaceArgb = 0xFF12233D; // navy-800 card
  static const int darkPaperArgb = 0xFF0A1628; // navy-950 background

  /// Gold accent: focus ring + leading rule. Light uses gold-600 (gold-500
  /// and gold-300 are banned as light-mode text/focus); dark uses gold-300.
  static const int lightAccentArgb = 0xFF7A5E0E;
  static const int darkAccentArgb = 0xFFE3C565;

  static const int lightTextArgb = 0xFF14213A;
  static const int darkTextArgb = 0xFFEDF2F8;
}

abstract final class StatusTokens {
  static const Map<StatusKind, StatusToken> all = {
    StatusKind.info: StatusToken(
      kind: StatusKind.info,
      labelKey: 'status.info',
      iconShape: StatusIconShape.circle,
      lightForegroundArgb: 0xFF175CD3,
      darkForegroundArgb: 0xFF7FB3F7,
    ),
    StatusKind.warning: StatusToken(
      kind: StatusKind.warning,
      labelKey: 'status.warning',
      iconShape: StatusIconShape.triangle,
      // Amber, deliberately distinct from leader gold.
      lightForegroundArgb: 0xFF9A6206,
      darkForegroundArgb: 0xFFFFB454,
    ),
    StatusKind.error: StatusToken(
      kind: StatusKind.error,
      labelKey: 'status.error',
      iconShape: StatusIconShape.octagon,
      lightForegroundArgb: 0xFFB42318,
      darkForegroundArgb: 0xFFFF8A7A,
    ),
    StatusKind.success: StatusToken(
      kind: StatusKind.success,
      labelKey: 'status.success',
      iconShape: StatusIconShape.checkCircle,
      lightForegroundArgb: 0xFF1B7A4D,
      darkForegroundArgb: 0xFF3ECF8E,
    ),
  };

  static StatusToken of(StatusKind kind) => all[kind]!;
}

/// The 14 UI languages (M-008 §4.1). RTL: ar, ur.
abstract final class StatusLocales {
  static const List<String> supported = [
    'ar', 'en', 'es', 'pt', 'fr', 'de', 'hi',
    'ur', 'id', 'tr', 'zh', 'ja', 'ko', 'ru',
  ];
  static const Set<String> rtl = {'ar', 'ur'};

  static bool isRtl(String localeCode) =>
      rtl.contains(localeCode.toLowerCase().split('-').first);

  /// Line-height factor per script group. Arabic/Urdu and Devanagari need
  /// taller lines so scaled text is not clipped; CJK sits between.
  static double lineHeightFactor(String localeCode) {
    switch (localeCode.toLowerCase().split('-').first) {
      case 'ar':
      case 'ur':
        return 1.7;
      case 'hi':
        return 1.6;
      case 'zh':
      case 'ja':
      case 'ko':
        return 1.5;
      default:
        return 1.45;
    }
  }
}

class StatusLayout {
  const StatusLayout({
    required this.fontSize,
    required this.lineHeightFactor,
    required this.iconSize,
    required this.horizontalPadding,
    required this.verticalPadding,
    required this.gap,
    required this.minHeight,
    required this.stacked,
  });

  final double fontSize;
  final double lineHeightFactor;
  final double iconSize;
  final double horizontalPadding;
  final double verticalPadding;
  final double gap;

  /// Minimum height for one line; the container must grow with wrapped
  /// text. There is no fixed height and no line cap.
  final double minHeight;

  /// True at large text scale / narrow width: icon+label row on top,
  /// message wraps full-width below instead of squeezing beside the icon.
  final bool stacked;

  double get lineHeightPx => fontSize * lineHeightFactor;

  /// Status text always wraps; ellipsis truncation is banned.
  bool get allowWrap => true;
  int? get maxLines => null;
  double get borderWidth => 1.5;
  double get focusRingWidth => 2;
  double get focusRingOffset => 2;
}

/// Resolve layout metrics that withstand user text scaling in all 14
/// languages. Font size follows the user's scale uncapped; padding, gap
/// and icon grow sub-linearly and cap, so text keeps the room.
StatusLayout resolveStatusLayout({
  required double textScale,
  required double availableWidth,
  required String localeCode,
}) {
  final scale = (textScale.isFinite && textScale > 0) ? textScale : 1.0;
  final width =
      (availableWidth.isFinite && availableWidth > 0) ? availableWidth : 390.0;
  final factor = StatusLocales.lineHeightFactor(localeCode);
  final fontSize = 14 * scale;
  final iconSize = math.min(28.0, math.max(20.0, 20 * math.sqrt(scale)));
  final horizontalPadding = math.min(20.0, 12 + 4 * (scale - 1).clamp(0.0, 2.0));
  final verticalPadding = math.min(16.0, 10 + 3 * (scale - 1).clamp(0.0, 2.0));
  final gap = math.min(14.0, 8 + 3 * (scale - 1).clamp(0.0, 2.0));
  final lineHeightPx = fontSize * factor;
  return StatusLayout(
    fontSize: fontSize,
    lineHeightFactor: factor,
    iconSize: iconSize,
    horizontalPadding: horizontalPadding,
    verticalPadding: verticalPadding,
    gap: gap,
    minHeight: verticalPadding * 2 + math.max(iconSize, lineHeightPx),
    stacked: scale >= 1.3 || width < 320,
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
