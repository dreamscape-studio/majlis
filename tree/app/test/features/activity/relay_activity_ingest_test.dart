import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/activity/activity.dart';
import 'package:majlis_app/features/chat/relay_transport.dart';
import 'package:majlis_app/features/saves/save_manager.dart';

// Relay ingest seam: poll -> strict parse -> recordAll -> ack.
// Pinned rules: ack only after the durable write, corrupt
// payloads never acked (redeliver, not dropped), redelivery
// dedupes to one inbox event.

ActivityEvent _event(String id) => ActivityEvent(
  id: id,
  screenId: 'approvals',
  kind: ActivityKind.approval,
  title: 'title $id',
  actor: 'agent',
  at: DateTime.utc(2027, 1, 1, 4),
);

class _FailingStore implements SaveStore {
  final InMemorySaveStore _inner = InMemorySaveStore();
  bool failWrites = false;

  @override
  Future<String?> read(String key) => _inner.read(key);

  @override
  Future<void> write(String key, String value) async {
    if (failWrites) throw StateError('planted write failure');
    await _inner.write(key, value);
  }

  @override
  Future<void> delete(String key) => _inner.delete(key);

  @override
  Future<List<String>> keysWithPrefix(String prefix) =>
      _inner.keysWithPrefix(prefix);
}

void main() {
  group('RelayActivityIngest', () {
    test('poll records batch and acks; second poll is empty', () async {
      var now = 0;
      final relay = LoopbackRelayTransport(nowMs: () => now);
      final repo = DurableActivityRepository(InMemorySaveStore());
      final ingest = RelayActivityIngest(
        transport: relay,
        repository: repo,
        queue: 'activity',
      );
      await relay.enqueue('activity', jsonEncode(_event('a').toJson()));
      await relay.enqueue('activity', jsonEncode(_event('b').toJson()));

      final result = await ingest.ingestOnce();
      expect(result.polled, 2);
      expect(result.recorded, 2);
      expect(result.acked, 2);
      expect(result.corruptIds, isEmpty);
      expect((await repo.load('approvals')).map((e) => e.id), ['a', 'b']);
      expect(relay.storedCount('activity'), 0);

      now += 60000;
      final again = await ingest.ingestOnce();
      expect(again.polled, 0);
      expect(again.recorded, 0);
    });

    test('corrupt payload is not acked and redelivers', () async {
      var now = 0;
      final relay = LoopbackRelayTransport(nowMs: () => now);
      final repo = DurableActivityRepository(InMemorySaveStore());
      final ingest = RelayActivityIngest(
        transport: relay,
        repository: repo,
        queue: 'activity',
      );
      await relay.enqueue('activity', jsonEncode(_event('a').toJson()));
      await relay.enqueue('activity', '{"v":1,"id":"x"}');

      final result = await ingest.ingestOnce();
      expect(result.recorded, 1);
      expect(result.acked, 1);
      expect(result.corruptIds, hasLength(1));
      expect(relay.storedCount('activity'), 1);

      now += 60000; // visibility timeout: corrupt redelivers
      final again = await ingest.ingestOnce();
      expect(again.polled, 1);
      expect(again.recorded, 0);
      expect(again.corruptIds, result.corruptIds);
    });

    test('write failure acks nothing; redelivery dedupes', () async {
      var now = 0;
      final relay = LoopbackRelayTransport(nowMs: () => now);
      final store = _FailingStore()..failWrites = true;
      final repo = DurableActivityRepository(store);
      final ingest = RelayActivityIngest(
        transport: relay,
        repository: repo,
        queue: 'activity',
      );
      await relay.enqueue('activity', jsonEncode(_event('a').toJson()));
      await relay.enqueue('activity', jsonEncode(_event('a').toJson()));

      await expectLater(ingest.ingestOnce(), throwsStateError);
      expect(relay.storedCount('activity'), 2);
      expect(await repo.load('approvals'), isEmpty);

      store.failWrites = false;
      now += 60000;
      final result = await ingest.ingestOnce();
      expect(result.polled, 2);
      expect(result.recorded, 1); // duplicate id = one event
      expect(result.acked, 2);
      expect((await repo.load('approvals')), hasLength(1));
    });
  });
}
