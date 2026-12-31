// Activity events. Dedupe lives in the controller, keyed by [id];
// the same event arriving twice (relay retry, replay) is one event.
enum ActivityKind { message, task, approval, file, run, system }

class ActivityEvent {
  const ActivityEvent({
    required this.id,
    required this.screenId,
    required this.kind,
    required this.title,
    required this.actor,
    required this.at,
    this.detail = '',
  });

  final String id;
  final String screenId;
  final ActivityKind kind;
  final String title;
  final String actor;
  final DateTime at;
  final String detail;

  @override
  bool operator ==(Object other) => other is ActivityEvent && other.id == id;

  @override
  int get hashCode => id.hashCode;
}
