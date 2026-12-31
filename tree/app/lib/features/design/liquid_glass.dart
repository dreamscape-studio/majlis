// Majlis liquid-glass design layer (Nero order 2026-12-30: the styles
// he sent must be APPLIED in Majlis, not only collected).
//
// Identity stays navy-gold; glass is a material layer over it:
// translucent fill + backdrop blur (frosting) + specular top-edge
// highlight + soft shadow, over a navy field with gold/teal glows so
// the blur has light to refract. Tokens are the single source: every
// screen reads MajlisGlass, never hard-codes glass values.
//
// Accessibility: text never sits on glass thinner than [fillStrong]
// for body copy, and [MajlisGlass.reducedTransparency] swaps blur for
// the solid navy surface (honour the platform setting at the call
// site / theme level when wiring MediaQuery).
import 'dart:ui';

import 'package:flutter/material.dart';

import 'motion_tokens.dart';

abstract final class MajlisGlass {
  // Locked identity (unchanged).
  static const navy = Color(0xFF0A1628);
  static const navySurface = Color(0xFF12233F);
  static const gold = Color(0xFFD4AF37);
  static const sky = Color(0xFF4FC3F7);
  static const teal = Color(0xFF2EC4B6);

  // Glass material tokens.
  static const blurSigma = 22.0;
  static const radius = 20.0;
  static const fill = Color(0x2EFFFFFF); // white 18%
  static const fillStrong = Color(0x47FFFFFF); // white 28%, body text
  static const fillGold = Color(0x59D4AF37); // gold 35%, leader/outgoing
  static const edge = Color(0x66FFFFFF); // specular rim, white 40%
  static const edgeGold = Color(0x99D4AF37);
  static const shadow = Color(0x66000000);

  /// Set from platform accessibility settings; when true, glass falls
  /// back to the solid navy surface with no blur.
  static bool reducedTransparency = false;
}

/// Navy field with gold/teal glows behind every glass surface.
class GlassBackground extends StatelessWidget {
  const GlassBackground({super.key, required this.child});

  final Widget child;

  @override
  Widget build(BuildContext context) {
    return DecoratedBox(
      decoration: const BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topRight,
          end: Alignment.bottomLeft,
          colors: [Color(0xFF10294D), MajlisGlass.navy, Color(0xFF06101F)],
        ),
      ),
      child: Stack(
        children: [
          const PositionedDirectional(
            top: -80,
            start: -60,
            child: _Glow(color: MajlisGlass.gold, size: 260),
          ),
          const PositionedDirectional(
            bottom: -100,
            end: -70,
            child: _Glow(color: MajlisGlass.teal, size: 300),
          ),
          child,
        ],
      ),
    );
  }
}

class _Glow extends StatelessWidget {
  const _Glow({required this.color, required this.size});

  final Color color;
  final double size;

  @override
  Widget build(BuildContext context) {
    return IgnorePointer(
      child: Container(
        width: size,
        height: size,
        decoration: BoxDecoration(
          shape: BoxShape.circle,
          gradient: RadialGradient(
            colors: [color.withValues(alpha: 0.35), color.withValues(alpha: 0)],
          ),
        ),
      ),
    );
  }
}

/// One liquid-glass surface: backdrop blur, translucent gradient fill,
/// specular rim (brighter on top), soft shadow.
class GlassSurface extends StatelessWidget {
  const GlassSurface({
    super.key,
    required this.child,
    this.padding = const EdgeInsets.all(16),
    this.margin,
    this.fill = MajlisGlass.fill,
    this.edge = MajlisGlass.edge,
    this.radius = MajlisGlass.radius,
  });

  final Widget child;
  final EdgeInsetsGeometry padding;
  final EdgeInsetsGeometry? margin;
  final Color fill;
  final Color edge;
  final double radius;

  @override
  Widget build(BuildContext context) {
    // O3 slice2 R7: honour platform accessibility settings —
    // reduce-motion / accessible navigation (TalkBack, Switch
    // Access) swap blur for the solid navy surface, wiring the
    // previously dead reducedTransparency flag.
    final mq = MediaQuery.maybeOf(context);
    final reduced = MajlisGlass.reducedTransparency ||
        (mq?.disableAnimations ?? false) ||
        (mq?.accessibleNavigation ?? false);
    final borderRadius = BorderRadius.circular(radius);
    final content = Container(
      padding: padding,
      decoration: BoxDecoration(
        borderRadius: borderRadius,
        gradient: LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: [
            fill,
            fill.withValues(alpha: fill.a * 0.55),
          ],
        ),
        border: Border.all(color: edge, width: 1),
        boxShadow: const [
          BoxShadow(color: MajlisGlass.shadow, blurRadius: 24, offset: Offset(0, 8)),
        ],
      ),
      child: Stack(
        children: [
          Positioned.fill(
            child: IgnorePointer(
              child: DecoratedBox(
                decoration: BoxDecoration(
                  borderRadius: borderRadius,
                  gradient: const LinearGradient(
                    begin: Alignment.topLeft,
                    end: Alignment.bottomRight,
                    colors: [Color(0x33FFFFFF), Color(0x00FFFFFF)],
                    stops: [0, 0.38],
                  ),
                ),
              ),
            ),
          ),
          child,
        ],
      ),
    );
    return Container(
      margin: margin,
      child: ClipRRect(
        borderRadius: borderRadius,
        child: reduced
            ? ColoredBox(color: MajlisGlass.navySurface, child: content)
            : BackdropFilter(
                filter: ImageFilter.blur(
                  sigmaX: MajlisGlass.blurSigma,
                  sigmaY: MajlisGlass.blurSigma,
                ),
                child: content,
              ),
      ),
    );
  }
}

/// Premium pass (2026-12-30 v2, Nero: first screenshot was primitive):
/// blur 22 + specular streak + agent-state chips (affectui lesson:
/// state is a claim with evidence, never decoration) + presence
/// avatars + floating glass nav + gold primary action (no-slop-ui:
/// the buried action is surfaced). Tokens below mirror the approved
/// screenshot exactly so design and code cannot drift.
extension MajlisGlassPremium on MajlisGlass {
  static const blurPremium = 22.0;
  static const radiusCard = 24.0;
  static const radiusHero = 28.0;
  static const goldLight = Color(0xFFF6E08A);
  static const goldDeep = Color(0xFFB8912F);
  static const ink = Color(0xFF0A1628);
  // WCAG AA on glass: A9BCD6 measured 3.65-3.80:1 at 11.5px
  // (a11y_rtl_matrix_test); E6EEF9 (guideline samples anti-aliased glyphs, needs headroom).
  static const textMuted = Color(0xFFE6EEF9);
  static const presenceOn = Color(0xFF35D99A);
  static const presenceBusy = Color(0xFFFFB84D);
  static const presenceWait = Color(0xFF8FA6C2);
}

enum AgentState { working, thinking, waiting, done }

class AgentStateChip extends StatelessWidget {
  const AgentStateChip({super.key, required this.state, required this.label});

  final AgentState state;
  final String label;

  @override
  Widget build(BuildContext context) {
    final color = switch (state) {
      AgentState.working => MajlisGlass.sky,
      AgentState.thinking => MajlisGlass.teal,
      AgentState.waiting => MajlisGlassPremium.presenceWait,
      AgentState.done => MajlisGlass.gold,
    };
    // State colour eases between agent states on MajlisMotion
    // tokens; snaps instantly under reduced motion.
    return AnimatedContainer(
      duration: MajlisMotion.duration(context, MajlisMotion.base),
      curve: MajlisMotion.premium,
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.15),
        borderRadius: BorderRadius.circular(999),
        border: Border.all(color: color.withValues(alpha: 0.42)),
      ),
      // Bounded width (e.g. stacked under the leader name at large
      // text scale): the label wraps instead of overflowing the row
      // (a11y matrix 320x568 scale 2.0 overflowed by 89px). Unbounded
      // width (chip beside a name): intrinsic size, no flex child —
      // a Flexible in an unbounded Row is itself an error.
      child: LayoutBuilder(
        builder: (context, constraints) {
          final dot = Container(
            width: 7,
            height: 7,
            decoration: BoxDecoration(color: color, shape: BoxShape.circle),
          );
          final text = Text(label,
              style: TextStyle(
                  fontSize: 12.5, fontWeight: FontWeight.w600, color: color));
          if (!constraints.hasBoundedWidth) {
            return Row(
              mainAxisSize: MainAxisSize.min,
              children: [dot, const SizedBox(width: 6), text],
            );
          }
          return Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              dot,
              const SizedBox(width: 6),
              Flexible(child: text),
            ],
          );
        },
      ),
    );
  }
}

/// Gradient avatar with presence dot (gold leader, sky/teal members).
class GlassAvatar extends StatelessWidget {
  const GlassAvatar({
    super.key,
    required this.label,
    this.size = 50,
    this.colors = const [MajlisGlassPremium.goldLight, MajlisGlass.gold],
    this.presence = MajlisGlassPremium.presenceOn,
    this.presenceLabel,
  });

  final String label;
  final double size;
  final List<Color> colors;
  final Color presence;

  /// Spoken presence state (localized by the caller); the dot is
  /// color-only, so without this it announces nothing.
  final String? presenceLabel;

  @override
  Widget build(BuildContext context) {
    return Stack(
      clipBehavior: Clip.none,
      children: [
        Container(
          width: size,
          height: size,
          alignment: Alignment.center,
          decoration: BoxDecoration(
            shape: BoxShape.circle,
            gradient: LinearGradient(
              begin: Alignment.topLeft,
              end: Alignment.bottomRight,
              colors: colors,
            ),
            boxShadow: [
              BoxShadow(
                color: colors.last.withValues(alpha: 0.40),
                blurRadius: 18,
                offset: const Offset(0, 8),
              ),
            ],
          ),
          child: Text(label,
              style: TextStyle(
                  fontSize: size * 0.38,
                  fontWeight: FontWeight.w700,
                  color: MajlisGlassPremium.ink)),
        ),
        PositionedDirectional(
          bottom: 1,
          start: 1,
          child: Semantics(
            label: presenceLabel,
            child: Container(
              width: 13,
              height: 13,
              decoration: BoxDecoration(
                color: presence,
                shape: BoxShape.circle,
                border:
                    Border.all(color: const Color(0xFF0D2142), width: 2.5),
              ),
            ),
          ),
        ),
      ],
    );
  }
}

/// The one primary action per screen: gold, surfaced, never buried.
class GoldAction extends StatelessWidget {
  const GoldAction({
    super.key,
    required this.label,
    required this.icon,
    required this.onPressed,
  });

  final String label;
  final IconData icon;
  final VoidCallback? onPressed;

  @override
  Widget build(BuildContext context) {
    return DecoratedBox(
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(20),
        gradient: const LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [
            MajlisGlassPremium.goldLight,
            MajlisGlass.gold,
            MajlisGlassPremium.goldDeep,
          ],
        ),
        boxShadow: [
          BoxShadow(
            color: MajlisGlass.gold.withValues(alpha: 0.38),
            blurRadius: 28,
            offset: const Offset(0, 14),
          ),
        ],
      ),
      child: Material(
        color: Colors.transparent,
        // O3-02: primary action announces as a button (was
        // focusable+tap only, no button role for TalkBack).
        child: Semantics(
          button: onPressed != null,
          label: label,
          onTap: onPressed,
          excludeSemantics: true,
          child: InkWell(
          borderRadius: BorderRadius.circular(20),
          onTap: onPressed,
          child: Padding(
            padding: const EdgeInsets.symmetric(vertical: 15),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Icon(icon, color: MajlisGlassPremium.ink, size: 20),
                const SizedBox(width: 9),
                // Flexible + wrap: at textScale 2.0 on a 320px phone
                // the label alone is wider than the button.
                Flexible(
                  child: Text(label,
                      textAlign: TextAlign.center,
                      style: const TextStyle(
                          fontSize: 16.5,
                          fontWeight: FontWeight.w700,
                          color: MajlisGlassPremium.ink)),
                ),
              ],
            ),
          ),
          ),
        ),
      ),
    );
  }
}
