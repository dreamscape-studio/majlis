// Majlis decision-inbox screen wiring (Q23): the caller contract
// MajlisDecisionInbox (Q06) declared but no screen implemented —
// "the caller passes real pending decisions and removes one only
// after its own approve/reject handling succeeds".
//
// This screen is that caller: it owns the pending list, runs the
// caller's async approve/reject handler, and removes a decision
// ONLY when the handler reports success (true). A false result or
// a throw keeps the decision in the queue and re-enables the
// actions; nothing is ever removed optimistically, so the inbox
// can never claim a decision was handled when it was not. While
// one decision is in flight all actions disable (the inbox widget
// disables per-callback, not per-card), which also makes double
// submission impossible from this surface.
//
// Copy stays caller-supplied via DecisionInboxStrings so the
// 14-locale catalog owns every string; the inbox keys
// (decisionInbox* title/empty/approve/reject/urgency/count,
// Q51) resolve through DecisionInboxStrings.fromLocalizations.
// No string is hard-coded here. Routed at /activity/approvals
// since Q54; a resolve-capable repository exists since Q61
// (DecisionActivityRepository) and, when injected, auto-supplies
// the router's approve/reject resolvers since Q69. The shipped
// default is the durable secure-backed repository (Q112), so
// approve/reject persist before reporting true; with the
// load-only stub (tests/previews) resolvers report false and
// decisions stay queued — never a fake resolution.
//
// Data surface: pending approvals are ActivityEvents of kind
// approval on the Activity approvals screen (catalog id
// 'approvals'); the adapter below maps exactly those, inventing
// nothing (no evidence label, normal urgency unless the caller
// knows better). activity_models.dart is a leaf (no imports), so
// the design feature can read its event type without a cycle.
import 'package:flutter/material.dart';

import '../../l10n/generated/app_localizations.dart';
import '../activity/activity_models.dart';
import 'decision_inbox.dart';

/// Caller-supplied copy for [DecisionInboxScreen]; the routing
/// slice that mounts the screen resolves it via
/// [DecisionInboxStrings.fromLocalizations].
class DecisionInboxStrings {
  const DecisionInboxStrings({
    required this.title,
    required this.emptyTitle,
    required this.emptyDetail,
    required this.approveLabel,
    required this.rejectLabel,
    required this.urgencyLabels,
    this.countSemanticsLabel,
  });

  /// Every string from the 14-locale catalog (decisionInbox*
  /// keys); Arabic copy is the golden-test wording, exact.
  factory DecisionInboxStrings.fromLocalizations(AppLocalizations l10n) {
    return DecisionInboxStrings(
      title: l10n.decisionInboxTitle,
      emptyTitle: l10n.decisionInboxEmptyTitle,
      emptyDetail: l10n.decisionInboxEmptyDetail,
      approveLabel: l10n.decisionInboxApprove,
      rejectLabel: l10n.decisionInboxReject,
      urgencyLabels: {
        DecisionUrgency.low: l10n.decisionInboxUrgencyLow,
        DecisionUrgency.normal: l10n.decisionInboxUrgencyNormal,
        DecisionUrgency.high: l10n.decisionInboxUrgencyHigh,
      },
      countSemanticsLabel: l10n.decisionInboxPendingCount,
    );
  }

  final String title;
  final String emptyTitle;
  final String emptyDetail;
  final String approveLabel;
  final String rejectLabel;
  final Map<DecisionUrgency, String> urgencyLabels;

  /// Spoken pending count for [count] (e.g. localised "3 waiting").
  /// Null falls back to the bare number inside the inbox widget.
  final String Function(int count)? countSemanticsLabel;
}

/// Resolves one decision. Return true only after the approval or
/// rejection is durably handled; false (or a throw) keeps the
/// decision queued. The screen removes nothing on its own.
typedef DecisionResolver = Future<bool> Function(MajlisDecision decision);

/// Maps one Activity event to a pending decision, or null when the
/// event is not an approval request. Evidence is never invented:
/// ActivityEvent carries none, so evidenceLabel stays null until a
/// real source supplies it.
MajlisDecision? decisionFromActivityEvent(
  ActivityEvent event, {
  DecisionUrgency urgency = DecisionUrgency.normal,
}) {
  if (event.kind != ActivityKind.approval) return null;
  return MajlisDecision(
    id: event.id,
    title: event.title,
    detail: event.detail,
    requestedBy: event.actor,
    urgency: urgency,
  );
}

/// The pending-decision queue inside an Activity event list:
/// approval-kind events only, in the order supplied (the caller
/// decides ordering; ActivityController sorts newest first).
List<MajlisDecision> decisionsFromActivityEvents(
  Iterable<ActivityEvent> events,
) {
  return [
    for (final event in events)
      if (decisionFromActivityEvent(event) case final decision?) decision,
  ];
}

/// Full-screen decision inbox. The pending list is seeded from
/// [initialDecisions] once; a caller whose source reloads remounts
/// the screen with a new ValueKey rather than mutating under an
/// in-flight resolution.
class DecisionInboxScreen extends StatefulWidget {
  const DecisionInboxScreen({
    super.key,
    required this.initialDecisions,
    required this.strings,
    required this.onApprove,
    required this.onReject,
    this.onResolutionError,
  });

  final List<MajlisDecision> initialDecisions;
  final DecisionInboxStrings strings;
  final DecisionResolver onApprove;
  final DecisionResolver onReject;

  /// Called when a resolver throws, so the caller can surface the
  /// failure in its own copy; the decision stays queued either way.
  final void Function(MajlisDecision decision, Object error)?
      onResolutionError;

  @override
  State<DecisionInboxScreen> createState() => _DecisionInboxScreenState();
}

class _DecisionInboxScreenState extends State<DecisionInboxScreen> {
  late final List<MajlisDecision> _pending = [...widget.initialDecisions];
  bool _inFlight = false;

  Future<void> _resolve(
    MajlisDecision decision,
    DecisionResolver resolver,
  ) async {
    if (_inFlight) return;
    setState(() => _inFlight = true);
    var handled = false;
    try {
      handled = await resolver(decision);
    } catch (error) {
      widget.onResolutionError?.call(decision, error);
    }
    if (!mounted) return;
    setState(() {
      _inFlight = false;
      // Removal is earned by the handler's success, never assumed.
      if (handled) _pending.removeWhere((d) => d.id == decision.id);
    });
  }

  @override
  Widget build(BuildContext context) {
    final strings = widget.strings;
    return Scaffold(
      backgroundColor: MajlisDecisionInbox.navy,
      body: SafeArea(
        child: SingleChildScrollView(
          child: MajlisDecisionInbox(
            decisions: List.unmodifiable(_pending),
            title: strings.title,
            emptyTitle: strings.emptyTitle,
            emptyDetail: strings.emptyDetail,
            approveLabel: strings.approveLabel,
            rejectLabel: strings.rejectLabel,
            urgencyLabels: strings.urgencyLabels,
            countSemanticsLabel:
                strings.countSemanticsLabel?.call(_pending.length),
            // Null callbacks disable every action while one
            // decision resolves; no double submission.
            onApprove: _inFlight
                ? null
                : (d) => _resolve(d, widget.onApprove),
            onReject:
                _inFlight ? null : (d) => _resolve(d, widget.onReject),
          ),
        ),
      ),
    );
  }
}
