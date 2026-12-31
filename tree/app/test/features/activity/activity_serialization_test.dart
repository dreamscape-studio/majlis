import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/activity/activity.dart';

// Q93: durable activity serialization (Q90 packet step 1). The
// record is the contract the durable repository will persist, so
// round-trips must be exact and corrupt records must throw —
// never silently drop, default a kind, or fake an empty inbox.

ActivityEvent _event({
  ActivityKind kind = ActivityKind.approval,
  DateTime? at,
  String detail = 'needs a decision',
}) => ActivityEvent(
  id: 'evt-1',
  screenId: 'approvals',
  kind: kind,
  title: 'Deploy request',
  actor: 'agent-7',
  at: at ?? DateTime.utc(2026, 12, 31, 16, 59, 31),
  detail: detail,
);

void main() {
  group('ActivityEvent serialization', () {
    test('round-trips every field through JSON text', () {
      final original = _event();
      final restored = ActivityEvent.fromJson(
        jsonDecode(jsonEncode(original.toJson())),
      );
      expect(restored.id, original.id);
      expect(restored.screenId, original.screenId);
      expect(restored.kind, original.kind);
      expect(restored.title, original.title);
      expect(restored.actor, original.actor);
      expect(restored.at, original.at);
      expect(restored.at.isUtc, isTrue);
      expect(restored.detail, original.detail);
    });

    test('round-trips every kind by name', () {
      for (final kind in ActivityKind.values) {
        final restored = ActivityEvent.fromJson(_event(kind: kind).toJson());
        expect(restored.kind, kind, reason: kind.name);
      }
    });

    test('local timestamp is stored as the same UTC instant', () {
      final local = DateTime(2026, 12, 31, 18, 59, 31);
      final json = _event(at: local).toJson();
      expect(json['at'], local.toUtc().toIso8601String());
      final restored = ActivityEvent.fromJson(json);
      expect(restored.at, local.toUtc());
      expect(restored.at.isUtc, isTrue);
    });

    test('empty detail round-trips', () {
      final restored = ActivityEvent.fromJson(_event(detail: '').toJson());
      expect(restored.detail, '');
    });

    test('unknown kind throws instead of defaulting', () {
      final json = _event().toJson()..['kind'] = 'teleport';
      expect(() => ActivityEvent.fromJson(json), throwsFormatException);
    });

    test('unknown version throws', () {
      final json = _event().toJson()..['v'] = 99;
      expect(() => ActivityEvent.fromJson(json), throwsFormatException);
    });

    test('missing or mistyped fields throw', () {
      for (final key in ['id', 'screenId', 'title', 'actor', 'at', 'detail']) {
        final missing = _event().toJson()..remove(key);
        expect(
          () => ActivityEvent.fromJson(missing),
          throwsFormatException,
          reason: 'missing $key',
        );
        final mistyped = _event().toJson()..[key] = 42;
        expect(
          () => ActivityEvent.fromJson(mistyped),
          throwsFormatException,
          reason: 'mistyped $key',
        );
      }
    });

    test('empty id or screenId throws', () {
      for (final key in ['id', 'screenId']) {
        final json = _event().toJson()..[key] = '';
        expect(
          () => ActivityEvent.fromJson(json),
          throwsFormatException,
          reason: key,
        );
      }
    });

    test('unparseable timestamp throws', () {
      final json = _event().toJson()..['at'] = 'next tuesday-ish';
      expect(() => ActivityEvent.fromJson(json), throwsFormatException);
    });

    test('non-map payload throws', () {
      for (final raw in [null, 'evt-1', 42, ['evt-1']]) {
        expect(() => ActivityEvent.fromJson(raw), throwsFormatException);
      }
    });
  });
}
