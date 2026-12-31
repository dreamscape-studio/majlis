// Majlis decision inbox (Q06): the AffectUI decision-inbox pattern
// (MIT, evaluated at c4ca5e1) reimplemented originally in Flutter —
// no upstream code copied. A queue of decisions an agent is waiting
// on, each surfaced with its evidence and exactly two exits
// (approve / reject), plus an honest empty state when nothing is
// waiting. The widget owns no state and invents no decisions: the
// caller passes real pending decisions and removes one only after
// its own approve/reject handling succeeds.
//
// Identity: navy #0A1628 field, gold #C9A227 primary action (the
// Q06-specified pair; MajlisGlass.gold D4AF37 is the brighter glass
// accent). RTL-safe: directional padding/alignment only, actions in
// reading order (approve first), count digits LTR via the odometer.
// Reduced motion: entrance/switch durations collapse to zero through
// MajlisMotion. All copy is caller-supplied so the 14-locale catalog
// owns every string; nothing is hard-coded here.
import 'package:flutter/material.dart';

import 'liquid_glass.dart';
import 'motion_tokens.dart';
import 'odometer_counter.dart';

enum DecisionUrgency { low, normal, high }

/// One pending decision. [evidenceLabel] is the AffectUI lesson
/// applied: state is a claim with evidence, so a request can carry
/// the proof the decider should see (e.g. "tests 53/53"), never
/// decoration. Null means the caller has no evidence to show.
class MajlisDecision {
  const MajlisDecision({
    required this.id,
    required this.title,
    required this.detail,
    required this.requestedBy,
    this.urgency = DecisionUrgency.normal,
    this.evidenceLabel,
  });

  final String id;
  final String title;
  final String detail;

  /// Who is waiting on this decision (agent/member name).
  final String requestedBy;
  final DecisionUrgency urgency;
  final String? evidenceLabel;
}

typedef MajlisDecisionCallback = void Function(MajlisDecision decision);

class MajlisDecisionInbox extends StatelessWidget {
  const MajlisDecisionInbox({
    super.key,
    required this.decisions,
    required this.title,
    required this.emptyTitle,
    required this.emptyDetail,
    required this.approveLabel,
    required this.rejectLabel,
    required this.urgencyLabels,
    this.onApprove,
    this.onReject,
    this.countSemanticsLabel,
  }) : assert(
         urgencyLabels.length == DecisionUrgency.values.length,
         'urgencyLabels must cover every DecisionUrgency',
       );

  /// Real pending decisions, in the order they should be decided.
  final List<MajlisDecision> decisions;
  final String title;
  final String emptyTitle;
  final String emptyDetail;
  final String approveLabel;
  final String rejectLabel;

  /// Localised label per urgency; colour is never the only signal.
  final Map<DecisionUrgency, String> urgencyLabels;

  /// Null disables the action (e.g. while a decision is in flight).
  final MajlisDecisionCallback? onApprove;
  final MajlisDecisionCallback? onReject;

  /// Spoken form of the pending count (e.g. localised "3 waiting").
  /// Defaults to the bare number.
  final String? countSemanticsLabel;

  static const navy = Color(0xFF0A1628);
  static const gold = Color(0xFFC9A227);

  @override
  Widget build(BuildContext context) {
    final duration = MajlisMotion.duration(context, MajlisMotion.base);
    return ColoredBox(
      color: navy,
      child: Padding(
        padding: const EdgeInsetsDirectional.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          mainAxisSize: MainAxisSize.min,
          children: [
            Row(
              children: [
                Expanded(
                  child: Semantics(
                    header: true,
                    child: Text(
                      title,
                      style: const TextStyle(
                        color: Colors.white,
                        fontSize: 22,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                  ),
                ),
                if (decisions.isNotEmpty) _countBadge(),
              ],
            ),
            const SizedBox(height: 16),
            AnimatedSwitcher(
              duration: duration,
              switchInCurve: MajlisMotion.premium,
              switchOutCurve: MajlisMotion.premium,
              child: decisions.isEmpty ? _emptyState() : _decisionList(context),
            ),
          ],
        ),
      ),
    );
  }

  Widget _countBadge() {
    return Semantics(
      container: true,
      liveRegion: true,
      label: countSemanticsLabel ?? '${decisions.length}',
      child: ExcludeSemantics(
        child: Container(
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 5),
          decoration: BoxDecoration(
            color: gold.withValues(alpha: 0.16),
            borderRadius: BorderRadius.circular(999),
            border: Border.all(color: gold.withValues(alpha: 0.55)),
          ),
          // Real count only; digits stay LTR inside RTL screens.
          child: MajlisOdometerCounter(
            value: decisions.length,
            style: const TextStyle(
              color: gold,
              fontSize: 14,
              fontWeight: FontWeight.w700,
            ),
          ),
        ),
      ),
    );
  }

  Widget _emptyState() {
    return Padding(
      key: const ValueKey('decision-inbox-empty'),
      padding: const EdgeInsetsDirectional.symmetric(vertical: 40),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Container(
            width: 72,
            height: 72,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              color: gold.withValues(alpha: 0.12),
              border: Border.all(color: gold.withValues(alpha: 0.55)),
            ),
            child: const Icon(Icons.done_all, color: gold, size: 34),
          ),
          const SizedBox(height: 16),
          Text(
            emptyTitle,
            textAlign: TextAlign.center,
            style: const TextStyle(
              color: Colors.white,
              fontSize: 18,
              fontWeight: FontWeight.w700,
            ),
          ),
          const SizedBox(height: 8),
          Text(
            emptyDetail,
            textAlign: TextAlign.center,
            style: const TextStyle(
              color: MajlisGlassPremium.textMuted,
              fontSize: 14,
              height: 1.45,
            ),
          ),
        ],
      ),
    );
  }

  Widget _decisionList(BuildContext context) {
    // Shrink-wrapped: the inbox embeds in a scrolling screen and
    // never fights it for the scroll gesture.
    return ListView.separated(
      key: const ValueKey('decision-inbox-list'),
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      itemCount: decisions.length,
      separatorBuilder: (_, _) => const SizedBox(height: 14),
      itemBuilder: (context, index) => _entrance(
        context,
        index,
        _DecisionCard(
          decision: decisions[index],
          approveLabel: approveLabel,
          rejectLabel: rejectLabel,
          urgencyLabel: urgencyLabels[decisions[index].urgency]!,
          onApprove: onApprove,
          onReject: onReject,
        ),
      ),
    );
  }

  /// Cards settle in with a short stagger; under reduced motion the
  /// duration is zero and they simply appear.
  Widget _entrance(BuildContext context, int index, Widget child) {
    final reduced = MajlisMotion.reducedMotion(context);
    return TweenAnimationBuilder<double>(
      tween: Tween<double>(begin: 0, end: 1),
      duration: reduced
          ? Duration.zero
          : MajlisMotion.base + Duration(milliseconds: 60 * index),
      curve: MajlisMotion.premium,
      builder: (context, t, child) => Opacity(
        opacity: t.clamp(0, 1),
        child: Transform.translate(
          offset: Offset(0, 12 * (1 - t)),
          child: child,
        ),
      ),
      child: child,
    );
  }
}

class _DecisionCard extends StatelessWidget {
  const _DecisionCard({
    required this.decision,
    required this.approveLabel,
    required this.rejectLabel,
    required this.urgencyLabel,
    required this.onApprove,
    required this.onReject,
  });

  final MajlisDecision decision;
  final String approveLabel;
  final String rejectLabel;
  final String urgencyLabel;
  final MajlisDecisionCallback? onApprove;
  final MajlisDecisionCallback? onReject;

  Color get _urgencyColor => switch (decision.urgency) {
    DecisionUrgency.low => MajlisGlassPremium.presenceWait,
    DecisionUrgency.normal => MajlisGlass.sky,
    DecisionUrgency.high => MajlisGlassPremium.presenceBusy,
  };

  @override
  Widget build(BuildContext context) {
    return Container(
      key: ValueKey('decision-${decision.id}'),
      padding: const EdgeInsetsDirectional.all(18),
      decoration: BoxDecoration(
        color: MajlisGlass.navySurface,
        borderRadius: BorderRadius.circular(MajlisGlassPremium.radiusCard),
        border: Border.all(
          color: decision.urgency == DecisionUrgency.high
              ? MajlisDecisionInbox.gold.withValues(alpha: 0.65)
              : MajlisGlass.edge.withValues(alpha: 0.35),
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        mainAxisSize: MainAxisSize.min,
        children: [
          Row(
            children: [
              _chip(
                icon: Icons.flag_outlined,
                label: urgencyLabel,
                color: _urgencyColor,
              ),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  decision.requestedBy,
                  textAlign: TextAlign.end,
                  overflow: TextOverflow.ellipsis,
                  style: const TextStyle(
                    color: MajlisGlassPremium.textMuted,
                    fontSize: 12.5,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),
          Text(
            decision.title,
            style: const TextStyle(
              color: Colors.white,
              fontSize: 17,
              fontWeight: FontWeight.w700,
              height: 1.3,
            ),
          ),
          const SizedBox(height: 6),
          Text(
            decision.detail,
            style: const TextStyle(
              color: MajlisGlassPremium.textMuted,
              fontSize: 14,
              height: 1.45,
            ),
          ),
          if (decision.evidenceLabel != null) ...[
            const SizedBox(height: 12),
            Align(
              alignment: AlignmentDirectional.centerStart,
              child: _chip(
                icon: Icons.verified_outlined,
                label: decision.evidenceLabel!,
                color: MajlisGlass.teal,
              ),
            ),
          ],
          const SizedBox(height: 16),
          Row(
            children: [
              Expanded(
                child: _actionButton(
                  key: ValueKey('decision-approve-${decision.id}'),
                  label: approveLabel,
                  icon: Icons.check,
                  filled: true,
                  onPressed: onApprove == null
                      ? null
                      : () => onApprove!(decision),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: _actionButton(
                  key: ValueKey('decision-reject-${decision.id}'),
                  label: rejectLabel,
                  icon: Icons.close,
                  filled: false,
                  onPressed: onReject == null
                      ? null
                      : () => onReject!(decision),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _chip({
    required IconData icon,
    required String label,
    required Color color,
  }) {
    return Container(
      padding: const EdgeInsetsDirectional.symmetric(
        horizontal: 10,
        vertical: 5,
      ),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.14),
        borderRadius: BorderRadius.circular(999),
        border: Border.all(color: color.withValues(alpha: 0.45)),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, color: color, size: 14),
          const SizedBox(width: 5),
          Text(
            label,
            style: TextStyle(
              color: color,
              fontSize: 12,
              fontWeight: FontWeight.w600,
            ),
          ),
        ],
      ),
    );
  }

  /// Gold filled approve / outlined reject, 52dp tall. The spoken
  /// label names the decision ("Approve: <title>") so repeated
  /// buttons stay distinguishable for screen readers.
  Widget _actionButton({
    required Key key,
    required String label,
    required IconData icon,
    required bool filled,
    required VoidCallback? onPressed,
  }) {
    final enabled = onPressed != null;
    final foreground = filled
        ? MajlisDecisionInbox.navy
        : MajlisGlassPremium.textMuted;
    return Opacity(
      opacity: enabled ? 1 : 0.45,
      child: DecoratedBox(
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(16),
          color: filled ? MajlisDecisionInbox.gold : Colors.transparent,
          border: filled
              ? null
              : Border.all(
                  color: MajlisGlassPremium.textMuted.withValues(alpha: 0.5),
                ),
        ),
        child: Material(
          color: Colors.transparent,
          child: Semantics(
            button: enabled,
            enabled: enabled,
            label: '$label: ${decision.title}',
            onTap: onPressed,
            excludeSemantics: true,
            child: InkWell(
              key: key,
              borderRadius: BorderRadius.circular(16),
              onTap: onPressed,
              child: SizedBox(
                height: 52,
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Icon(icon, color: foreground, size: 19),
                    const SizedBox(width: 7),
                    Flexible(
                      child: Text(
                        label,
                        overflow: TextOverflow.ellipsis,
                        style: TextStyle(
                          color: foreground,
                          fontSize: 15.5,
                          fontWeight: FontWeight.w700,
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
