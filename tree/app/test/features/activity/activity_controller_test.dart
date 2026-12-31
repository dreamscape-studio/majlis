import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/activity/activity.dart';

import 'activity_harness.dart';

void main() {
  group('ActivityController dedupe', () {
    test('duplicate ids collapse to one event', () {
      final c = ActivityController(const StubActivityRepository());
      c.ingest([ev('a'), ev('a'), ev('b')]);
      expect(c.dedupedCount, 2);
      c.ingest([ev('a'), ev('c')]);
      expect(c.dedupedCount, 3);
    });

    test('events sorted newest first', () {
      final c = ActivityController(const StubActivityRepository());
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
      final events = await const StubActivityRepository().load('help');
      expect(events.single.detail, contains('Stub'));
    });
  });
}
