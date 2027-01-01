import 'dart:convert';

import '../saves/save_manager.dart';
import 'activity_models.dart';
import 'activity_repository.dart';

/// Durable [DecisionActivityRepository] (Q97, Q90 packet step 2)
/// over an injected [SaveStore]-shaped async KV. The shipped
/// backend is the device secure store via SecureActivityStore
/// (Q112, Q108 packet option A), wired as the router default in
/// main.dart with the dotted `activity.v1` key; this class fixes
/// the repository semantics over whichever backend is injected,
/// so a later file-store/SaveManager backend stays a swap.
///
/// Semantics, each pinned by a test in
/// test/features/activity/durable_activity_repository_test.dart:
///  * Persist-before-true: [record] and [resolveDecision] return
///    true only after the new state has been written to the
///    store. The in-memory cache is mutated only after the write
///    succeeds, so a write failure throws with the event still
///    queued and no outcome recorded — never a fake resolution.
///  * Removal + outcome land in one single-key document write,
///    so this layer cannot persist a half-resolved state (event
///    gone but outcome lost, or outcome recorded but event still
///    queued). Atomicity of that one write is the backend's.
///  * Absent key = genuinely empty (honest empty inbox). A
///    corrupt payload throws [FormatException] on load instead
///    of being dropped, defaulted, or shown as fake-empty, and
///    stays throwing on retry (the cache is not poisoned with
///    an empty state).
///  * Unknown id, non-approval event, repeat resolution, and
///    duplicate/resolved-id [record] report false and write
///    nothing. Dedupe is by event id per screen; a resolved id
///    can never be re-recorded (no resurrection after restart).
///  * Operations are serialized in-process, so concurrent
///    record/resolve calls cannot lose each other's update.
///
/// Honest limits: the whole document is rewritten per change
/// (fine at inbox scale, not a journal); there is no
/// cross-process locking and no tamper-evidence here — both
/// belong to the backend choice (SaveManager adds HMAC/revision
/// semantics if Leader picks it). [outcomeOf] is synchronous by
/// interface, so it answers from the cache: call [open] (or any
/// load/record/resolve) first, otherwise it reports null for
/// not-yet-loaded state rather than guessing.
class DurableActivityRepository implements DecisionActivityRepository {
  DurableActivityRepository(
    this._store, {
    String storageKey = defaultStorageKey,
  }) : _storageKey = storageKey {
    if (storageKey.isEmpty) {
      throw ArgumentError.value(storageKey, 'storageKey', 'must not be empty');
    }
  }

  static const String defaultStorageKey = 'activity/v1';

  /// Document version. Bump only with a migration in [_decode];
  /// an unknown version is corrupt data, never a default.
  static const int documentVersion = 1;

  final SaveStore _store;
  final String _storageKey;

  /// Null until the persisted document has been loaded once.
  Map<String, List<ActivityEvent>>? _byScreen;
  Map<String, DecisionOutcome> _resolved = {};

  Future<void> _tail = Future<void>.value();

  /// Loads the persisted document now, so [outcomeOf] answers
  /// from durable state (e.g. right after a restart). Corrupt
  /// payloads throw here exactly as they do on [load].
  Future<void> open() => _serialized(_ensureLoaded);

  @override
  Future<List<ActivityEvent>> load(String screenId) {
    return _serialized(() async {
      await _ensureLoaded();
      return List.unmodifiable(_byScreen![screenId] ?? const []);
    });
  }

  /// Persists [event] (relay/agent ingest seam). Returns true
  /// only after the write succeeds; false, writing nothing, when
  /// the id already exists on that screen or was already
  /// resolved. A write failure throws and records nothing.
  Future<bool> record(ActivityEvent event) {
    return _serialized(() async {
      if (event.id.isEmpty || event.screenId.isEmpty) {
        throw ArgumentError('activity event id/screenId must not be empty');
      }
      await _ensureLoaded();
      if (_resolved.containsKey(event.id)) return false;
      final existing = _byScreen![event.screenId] ?? const [];
      if (existing.any((candidate) => candidate.id == event.id)) {
        return false;
      }
      final next = _copyOf(_byScreen!);
      next.putIfAbsent(event.screenId, () => []).add(event);
      await _persist(next, _resolved);
      _byScreen = next;
      return true;
    });
  }

  /// Batch ingest (relay/agent seam): records every new event
  /// in [events] with ONE document write, returning how many
  /// were recorded. Duplicates within the batch, ids already
  /// queued on their screen, and already-resolved ids are
  /// skipped (same dedupe rule as [record]); an invalid event
  /// throws before anything is written, and a write failure
  /// throws with nothing recorded — never a partial batch.
  Future<int> recordAll(List<ActivityEvent> events) {
    return _serialized(() async {
      for (final event in events) {
        if (event.id.isEmpty || event.screenId.isEmpty) {
          throw ArgumentError(
            'activity event id/screenId must not be empty',
          );
        }
      }
      await _ensureLoaded();
      final next = _copyOf(_byScreen!);
      final seenInBatch = <String>{};
      var recorded = 0;
      for (final event in events) {
        if (!seenInBatch.add('${event.screenId}\u0000${event.id}')) {
          continue;
        }
        if (_resolved.containsKey(event.id)) continue;
        final existing = next[event.screenId] ?? const [];
        if (existing.any((candidate) => candidate.id == event.id)) {
          continue;
        }
        next.putIfAbsent(event.screenId, () => []).add(event);
        recorded++;
      }
      if (recorded == 0) return 0;
      await _persist(next, _resolved);
      _byScreen = next;
      return recorded;
    });
  }

  @override
  Future<bool> resolveDecision({
    required String screenId,
    required String decisionId,
    required DecisionOutcome outcome,
  }) {
    return _serialized(() async {
      await _ensureLoaded();
      if (_resolved.containsKey(decisionId)) return false;
      final events = _byScreen![screenId];
      if (events == null) return false;
      final pending = events.any(
        (event) =>
            event.id == decisionId && event.kind == ActivityKind.approval,
      );
      if (!pending) return false;
      final next = _copyOf(_byScreen!);
      // Remove every copy of the id on this screen so a reload
      // cannot resurrect it (same rule as the in-memory impl).
      next[screenId]!.removeWhere((event) => event.id == decisionId);
      final nextResolved = {..._resolved, decisionId: outcome};
      // Persist before true, and before mutating the cache: if
      // this write throws, the decision stays queued everywhere.
      await _persist(next, nextResolved);
      _byScreen = next;
      _resolved = nextResolved;
      return true;
    });
  }

  @override
  DecisionOutcome? outcomeOf(String decisionId) =>
      _byScreen == null ? null : _resolved[decisionId];

  Future<T> _serialized<T>(Future<T> Function() operation) {
    final result = _tail.then((_) => operation());
    // Keep the chain alive for the next operation even when this
    // one throws; the caller still sees the original error.
    _tail = result.then<void>(
      (_) {},
      onError: (Object error, StackTrace stackTrace) {},
    );
    return result;
  }

  Future<void> _ensureLoaded() async {
    if (_byScreen != null) return;
    final raw = await _store.read(_storageKey);
    if (raw == null) {
      _byScreen = {};
      _resolved = {};
      return;
    }
    // Assign only after the whole document parses: a corrupt
    // payload leaves the repository unloaded, so every retry
    // throws instead of serving a fake-empty inbox.
    final decoded = _decode(raw);
    _byScreen = decoded.$1;
    _resolved = decoded.$2;
  }

  Future<void> _persist(
    Map<String, List<ActivityEvent>> byScreen,
    Map<String, DecisionOutcome> resolved,
  ) {
    final screens = byScreen.keys.where((s) => byScreen[s]!.isNotEmpty).toList()
      ..sort();
    final outcomeIds = resolved.keys.toList()..sort();
    final document = {
      'v': documentVersion,
      'events': {
        for (final screen in screens)
          screen: [for (final event in byScreen[screen]!) event.toJson()],
      },
      'outcomes': {
        for (final id in outcomeIds) id: resolved[id]!.name,
      },
    };
    return _store.write(_storageKey, jsonEncode(document));
  }

  (Map<String, List<ActivityEvent>>, Map<String, DecisionOutcome>) _decode(
    String raw,
  ) {
    final Object? decoded;
    try {
      decoded = jsonDecode(raw);
    } on FormatException catch (error) {
      throw FormatException(
        'durable activity document is corrupt: ${error.message}',
      );
    }
    if (decoded is! Map) {
      throw const FormatException('durable activity document is not a map');
    }
    if (decoded['v'] != documentVersion) {
      throw FormatException(
        'unsupported durable activity document version: ${decoded['v']}',
      );
    }
    final rawEvents = decoded['events'];
    final rawOutcomes = decoded['outcomes'];
    if (rawEvents is! Map || rawOutcomes is! Map) {
      throw const FormatException(
        'durable activity document events/outcomes invalid',
      );
    }
    final byScreen = <String, List<ActivityEvent>>{};
    for (final entry in rawEvents.entries) {
      final screenId = entry.key;
      final records = entry.value;
      if (screenId is! String || screenId.isEmpty || records is! List) {
        throw const FormatException(
          'durable activity document screen entry invalid',
        );
      }
      final seen = <String>{};
      final events = <ActivityEvent>[];
      for (final record in records) {
        // Strict per-record parse (Q93): corrupt records throw.
        final event = ActivityEvent.fromJson(record);
        if (event.screenId != screenId) {
          throw FormatException(
            'activity record ${event.id} filed under wrong screen',
          );
        }
        // Dedupe by id on load (relay retry = one event).
        if (seen.add(event.id)) events.add(event);
      }
      byScreen[screenId] = events;
    }
    final resolved = <String, DecisionOutcome>{};
    for (final entry in rawOutcomes.entries) {
      final decisionId = entry.key;
      final outcome = DecisionOutcome.values
          .where((candidate) => candidate.name == entry.value)
          .firstOrNull;
      if (decisionId is! String || decisionId.isEmpty || outcome == null) {
        throw const FormatException(
          'durable activity document outcome entry invalid',
        );
      }
      resolved[decisionId] = outcome;
    }
    return (byScreen, resolved);
  }

  Map<String, List<ActivityEvent>> _copyOf(
    Map<String, List<ActivityEvent>> source,
  ) => {
    for (final entry in source.entries) entry.key: [...entry.value],
  };
}
