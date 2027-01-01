import 'activity_models.dart';

/// Source of Activity events. The shipped source is
/// DurableActivityRepository over the device secure store
/// (main.dart, Q112), honestly empty until relay/agent ingest
/// records real events; the stub below is the labelled local
/// stand-in for tests/previews, never presented as real data.
abstract interface class ActivityRepository {
  Future<List<ActivityEvent>> load(String screenId);
}

/// How a pending approval decision was settled.
enum DecisionOutcome { approved, rejected }

/// A repository that can actually settle pending approval
/// decisions (Q61), not just load them. [resolveDecision] returns
/// true only when a pending approval-kind event with that id was
/// present on that screen and has been removed and recorded;
/// an unknown id, a non-approval event, or an already-resolved
/// decision returns false and changes nothing. Callers (the
/// decision inbox via the router's onApprove/onRejectDecision
/// seams) remove a decision from the queue only on true, so
/// resolution is never optimistic or faked. The load-only stub
/// below deliberately does not implement this interface.
abstract interface class DecisionActivityRepository
    extends ActivityRepository {
  Future<bool> resolveDecision({
    required String screenId,
    required String decisionId,
    required DecisionOutcome outcome,
  });

  /// The recorded outcome for [decisionId], or null while it is
  /// still pending (or was never known).
  DecisionOutcome? outcomeOf(String decisionId);
}

/// In-memory [DecisionActivityRepository]: resolution is a real
/// state change in this instance (the event leaves [load] results
/// and the outcome is recorded), but it is not durable storage —
/// tests/previews only, never the shipped default (that is
/// DurableActivityRepository over the secure store, Q112, which
/// persists before reporting true).
class InMemoryActivityRepository implements DecisionActivityRepository {
  InMemoryActivityRepository(Map<String, List<ActivityEvent>> byScreen)
      : _byScreen = {
          for (final entry in byScreen.entries) entry.key: [...entry.value],
        };

  final Map<String, List<ActivityEvent>> _byScreen;
  final Map<String, DecisionOutcome> _resolved = {};

  @override
  Future<List<ActivityEvent>> load(String screenId) async =>
      List.unmodifiable(_byScreen[screenId] ?? const []);

  @override
  Future<bool> resolveDecision({
    required String screenId,
    required String decisionId,
    required DecisionOutcome outcome,
  }) async {
    final events = _byScreen[screenId];
    if (events == null || _resolved.containsKey(decisionId)) {
      return false;
    }
    final pending = events.any(
      (event) =>
          event.id == decisionId && event.kind == ActivityKind.approval,
    );
    if (!pending) return false;
    // Remove every copy of the id on this screen (relay retries
    // dedupe by id elsewhere) so a reload cannot resurrect it.
    events.removeWhere((event) => event.id == decisionId);
    _resolved[decisionId] = outcome;
    return true;
  }

  @override
  DecisionOutcome? outcomeOf(String decisionId) => _resolved[decisionId];
}

/// Stub: deterministic sample events for development and tests.
/// Load-only by design: it does not implement
/// [DecisionActivityRepository], so it can never report a
/// decision resolved.
/// Display strings are injected by the caller from AppLocalizations
/// (activityStubTitle/activityStubDetail + appName for the actor,
/// 2026-12-31) so the labelled stub reads in the user's locale;
/// no hardcoded ar/en mix remains here.
class StubActivityRepository implements ActivityRepository {
  const StubActivityRepository({
    required this.title,
    required this.actor,
    required this.detail,
  });

  final String title;
  final String actor;
  final String detail;

  @override
  Future<List<ActivityEvent>> load(String screenId) async {
    final base = DateTime(2026, 12, 30, 12);
    return [
      ActivityEvent(
        id: 'stub-$screenId-1',
        screenId: screenId,
        kind: ActivityKind.system,
        title: title,
        actor: actor,
        at: base,
        detail: detail,
      ),
    ];
  }
}
