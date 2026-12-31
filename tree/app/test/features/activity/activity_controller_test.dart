import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/activity/activity.dart';

import 'activity_harness.dart';

// Stub strings are injected from AppLocalizations in the app
// (activityStubTitle/activityStubDetail + appName, 2026-12-31);
// tests pass the English catalog values directly.
const _stub = StubActivityRepository(
  title: 'Sample data',
  actor: 'Majlis',
  detail: 'Stub data — not real activity.',
);

void main() {
  group('ActivityController dedupe', () {
    test('duplicate ids collapse to one event', () {
      final c = ActivityController(_stub);
      c.ingest([ev('a'), ev('a'), ev('b')]);
      expect(c.dedupedCount, 2);
      c.ingest([ev('a'), ev('c')]);
      expect(c.dedupedCount, 3);
    });

    test('events sorted newest first', () {
      final c = ActivityController(_stub);
      c.ingest([ev('old', minute: 1), ev('new', minute: 9)]);
      expect(c.events.first.id, 'new');
    });

    test('load ingests repository events once', () async {
      final c = ActivityController(
        InMemoryActivityRepository({
          'overview': [ev('x'), ev('x')],
        }),
      );
      await c.load('overview');
      expect(c.dedupedCount, 1);
      expect(c.error, isNull);
    });

    test('stub is labelled stub data', () async {
      final events = await _stub.load('help');
      expect(events.single.detail, contains('Stub'));
      expect(events.single.title, 'Sample data');
      expect(events.single.actor, 'Majlis');
    });
  });
}
