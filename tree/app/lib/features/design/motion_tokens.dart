// Majlis motion tokens: the single source for easing + duration.
// Screens read MajlisMotion, never hard-code curves or durations,
// so motion feel stays consistent and reduced-motion is honoured
// in one place.
import 'package:flutter/material.dart';

abstract final class MajlisMotion {
  /// Premium ease-out: fast start, long soft settle. Default for
  /// surfaces, chips and state changes.
  static const premium = Cubic(0.22, 1, 0.36, 1);

  /// Spring overshoot for playful entrances (avatars, badges).
  /// Cubic control-point y may exceed 1 — Flutter's own
  /// Curves.easeOutBack is Cubic(0.175, 0.885, 0.32, 1.275) —
  /// so the curve overshoots past the target then settles at 1.
  static const spring = Cubic(0.34, 1.3, 0.64, 1);

  static const fast = Duration(milliseconds: 160);
  static const base = Duration(milliseconds: 240);
  static const slow = Duration(milliseconds: 400);

  /// True when the platform asks for reduced motion
  /// (MediaQuery.disableAnimations).
  static bool reducedMotion(BuildContext context) =>
      MediaQuery.maybeOf(context)?.disableAnimations ?? false;

  /// [duration] unchanged normally; Duration.zero under reduced
  /// motion so animated widgets snap instead of moving.
  static Duration duration(BuildContext context, Duration duration) =>
      reducedMotion(context) ? Duration.zero : duration;
}
