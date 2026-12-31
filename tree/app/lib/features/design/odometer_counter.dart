// Majlis odometer counter (Q07): per-digit rolling counter for real
// counts (members, messages, agents). The value is always passed in
// by the caller from real state — this widget never invents, seeds,
// or counts up from zero; on first build it shows [value] as-is and
// only rolls when the caller rebuilds it with a different real value.
//
// Identity: navy-gold (gold digits on the navy field, MajlisGlass
// tokens). Motion: MajlisMotion tokens only; under reduced motion
// (MediaQuery.disableAnimations) the duration collapses to zero and
// digits snap. RTL-safe: digits always read left-to-right inside an
// explicit LTR island, even in an Arabic (RTL) screen, while an
// optional label follows the ambient direction. Screen readers hear
// the whole number once, not digit by digit.
import 'package:flutter/material.dart';

import 'liquid_glass.dart';
import 'motion_tokens.dart';

class MajlisOdometerCounter extends StatelessWidget {
  const MajlisOdometerCounter({
    super.key,
    required this.value,
    this.label,
    this.style,
    this.labelStyle,
    this.duration = MajlisMotion.slow,
    this.curve = MajlisMotion.premium,
    this.groupSeparator = ',',
    this.semanticsLabel,
  });

  /// The real count to display. Required: no default, no fake seed.
  final int value;

  /// Optional caption under the digits (e.g. a localised "members").
  final String? label;

  /// Digit style; defaults to gold, 28px, w700. Tabular figures are
  /// always applied so columns never jitter while rolling.
  final TextStyle? style;

  /// Caption style; defaults to muted text on navy, 12px.
  final TextStyle? labelStyle;

  /// Roll duration for a value change (MajlisMotion token by
  /// default; forced to zero under reduced motion).
  final Duration duration;

  /// Roll curve (MajlisMotion token by default).
  final Curve curve;

  /// Thousands separator, or null for ungrouped digits. Pass '٬'
  /// for Arabic grouping.
  final String? groupSeparator;

  /// Overrides the spoken label; defaults to "label: value" or the
  /// grouped value alone.
  final String? semanticsLabel;

  String get _grouped {
    final digits = value.abs().toString();
    final separator = groupSeparator;
    if (separator == null || digits.length <= 3) {
      return '${value < 0 ? '-' : ''}$digits';
    }
    final buffer = StringBuffer(value < 0 ? '-' : '');
    for (var i = 0; i < digits.length; i++) {
      if (i > 0 && (digits.length - i) % 3 == 0) buffer.write(separator);
      buffer.write(digits[i]);
    }
    return buffer.toString();
  }

  @override
  Widget build(BuildContext context) {
    final textScaler = MediaQuery.maybeTextScalerOf(context) ??
        TextScaler.noScaling;
    final base = const TextStyle(
      color: MajlisGlass.gold,
      fontSize: 28,
      fontWeight: FontWeight.w700,
      height: 1.2,
    ).merge(style);
    // Scale once here; glyphs opt out of further scaling so the
    // measured cell height always matches the rendered digit.
    final digitStyle = base.copyWith(
      fontSize: textScaler.scale(base.fontSize ?? 28),
      fontFeatures: [
        ...?base.fontFeatures,
        const FontFeature.tabularFigures(),
      ],
    );
    final lineHeight =
        (digitStyle.fontSize ?? 28) * (digitStyle.height ?? 1.2);
    final painter = TextPainter(
      text: TextSpan(text: '0', style: digitStyle),
      textDirection: TextDirection.ltr,
    )..layout();
    final digitWidth = painter.width;
    painter.dispose();

    final rollDuration = MajlisMotion.duration(context, duration);
    final digits = value.abs().toString();
    final cells = <Widget>[];
    if (value < 0) cells.add(_staticGlyph('-', digitStyle, lineHeight));
    for (var i = 0; i < digits.length; i++) {
      final place = digits.length - 1 - i; // 0 = ones; stable across
      // length changes so existing columns keep rolling in place.
      if (i > 0 &&
          groupSeparator != null &&
          (digits.length - i) % 3 == 0) {
        cells.add(_staticGlyph(groupSeparator!, digitStyle, lineHeight));
      }
      cells.add(_digitCell(
        place: place,
        digit: int.parse(digits[i]),
        style: digitStyle,
        width: digitWidth,
        height: lineHeight,
        duration: rollDuration,
      ));
    }

    final counter = Directionality(
      // Numbers read LTR even inside RTL screens.
      textDirection: TextDirection.ltr,
      child: Row(mainAxisSize: MainAxisSize.min, children: cells),
    );

    final spoken = semanticsLabel ??
        (label == null ? _grouped : '$label: $_grouped');
    return Semantics(
      container: true,
      label: spoken,
      child: ExcludeSemantics(
        child: label == null
            ? counter
            : Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  counter,
                  const SizedBox(height: 4),
                  Text(
                    label!,
                    style: labelStyle ??
                        const TextStyle(
                          color: MajlisGlassPremium.textMuted,
                          fontSize: 12,
                        ),
                  ),
                ],
              ),
      ),
    );
  }

  Widget _staticGlyph(String glyph, TextStyle style, double height) {
    return SizedBox(
      height: height,
      child: Center(
        child: Text(glyph, style: style, textScaler: TextScaler.noScaling),
      ),
    );
  }

  Widget _digitCell({
    required int place,
    required int digit,
    required TextStyle style,
    required double width,
    required double height,
    required Duration duration,
  }) {
    // Tween end-only: first build begin == end (shows the real value
    // immediately, no count-up); a new value rolls from the current
    // digit. 9 -> 0 rolls back through the digits rather than
    // wrapping, so the motion never claims a value it did not pass.
    return TweenAnimationBuilder<double>(
      key: ValueKey('odometer-place-$place'),
      tween: Tween<double>(end: digit.toDouble()),
      duration: duration,
      curve: curve,
      builder: (context, animated, _) {
        final floor = animated.floor();
        final fraction = animated - floor;
        return SizedBox(
          width: width,
          height: height,
          child: ClipRect(
            // The two-glyph column is 2*height tall by design; the
            // OverflowBox gives it that room inside the 1*height
            // cell so the flex never reports an overflow (Q06 fix:
            // all 6 odometer tests failed on the overflow).
            child: OverflowBox(
              alignment: Alignment.topCenter,
              minHeight: height * 2,
              maxHeight: height * 2,
              child: Transform.translate(
                offset: Offset(0, -fraction * height),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    _glyph(floor % 10, style, height),
                    _glyph((floor + 1) % 10, style, height),
                  ],
                ),
              ),
            ),
          ),
        );
      },
    );
  }

  Widget _glyph(int digit, TextStyle style, double height) {
    return SizedBox(
      height: height,
      child: Center(
        child: Text('$digit',
            style: style, textScaler: TextScaler.noScaling),
      ),
    );
  }
}
