import 'activity_models.dart';

/// Source of Activity events. Production wiring (relay/store) lands
/// behind this interface; the stub below is the labelled local
/// stand-in, never presented as real data.
abstract interface class ActivityRepository {
  Future<List<ActivityEvent>> load(String screenId);
}

class InMemoryActivityRepository implements ActivityRepository {
  InMemoryActivityRepository(this._byScreen);

  final Map<String, List<ActivityEvent>> _byScreen;

  @override
  Future<List<ActivityEvent>> load(String screenId) async =>
      List.unmodifiable(_byScreen[screenId] ?? const []);
}

/// Stub: deterministic sample events for development and tests.
class StubActivityRepository implements ActivityRepository {
  const StubActivityRepository();

  @override
  Future<List<ActivityEvent>> load(String screenId) async {
    final base = DateTime(2026, 12, 30, 12);
    return [
      ActivityEvent(
        id: 'stub-$screenId-1',
        screenId: screenId,
        kind: ActivityKind.system,
        title: 'بيانات تجريبية',
        actor: 'مجلس',
        at: base,
        detail: 'Stub data — not real activity.',
      ),
    ];
  }
}
