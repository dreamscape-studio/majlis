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

  /// Durable record version (Q93, successor to the Q90 packet).
  /// Bump only with a migration in [ActivityEvent.fromJson]; an
  /// unknown version is corrupt data, never a default.
  static const int recordVersion = 1;

  /// Serializes for the durable activity store. [kind] is stored by
  /// name (enum order may change; names are the contract) and [at]
  /// as a UTC ISO-8601 instant so a restart in another timezone
  /// reads back the same moment.
  Map<String, Object?> toJson() => {
    'v': recordVersion,
    'id': id,
    'screenId': screenId,
    'kind': kind.name,
    'title': title,
    'actor': actor,
    'at': at.toUtc().toIso8601String(),
    'detail': detail,
  };

  /// Parses a durable record written by [toJson]. Strict by design:
  /// a non-map payload, unknown version, unknown kind, missing or
  /// mistyped field, empty id/screenId, or unparseable timestamp
  /// throws [FormatException]. A corrupt record must surface as a
  /// load error in the inbox, never be silently dropped, defaulted
  /// to a guessed kind, or shown as a fake empty state (Q90 rule).
  factory ActivityEvent.fromJson(Object? raw) {
    if (raw is! Map) {
      throw const FormatException('activity record is not a map');
    }
    if (raw['v'] != recordVersion) {
      throw FormatException(
        'unsupported activity record version: ${raw['v']}',
      );
    }
    String field(String name, {bool nonEmpty = false}) {
      final value = raw[name];
      if (value is! String || (nonEmpty && value.isEmpty)) {
        throw FormatException('activity record field $name invalid');
      }
      return value;
    }

    final kindName = field('kind', nonEmpty: true);
    final kind = ActivityKind.values
        .where((candidate) => candidate.name == kindName)
        .firstOrNull;
    if (kind == null) {
      throw FormatException('unknown activity kind: $kindName');
    }
    final at = DateTime.tryParse(field('at', nonEmpty: true));
    if (at == null) {
      throw const FormatException('activity record timestamp invalid');
    }
    return ActivityEvent(
      id: field('id', nonEmpty: true),
      screenId: field('screenId', nonEmpty: true),
      kind: kind,
      title: field('title'),
      actor: field('actor'),
      at: at.toUtc(),
      detail: field('detail'),
    );
  }

  @override
  bool operator ==(Object other) => other is ActivityEvent && other.id == id;

  @override
  int get hashCode => id.hashCode;
}
