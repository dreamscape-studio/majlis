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
