// Concurrent flush serialization: overlapping flush() calls (send +
// manual dead-letter retry, future background poller) must not
// double-send, double-count attempts, duplicate journal lines, or
// crash dead-lettering the same key twice.
import 'dart:async';
import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/chat/outbox.dart';

void main() {
  group('DurableOutbox concurrent flush', () {
    DurableOutbox outboxOn(List<String> lines, {int maxAttempts = 5}) =>
        DurableOutbox(
          (read: () => List.of(lines), append: (line) async => lines.add(line)),
          maxAttempts: maxAttempts,
        );

    int journalCount(List<String> lines, String kind, String key) => lines
        .map((l) => jsonDecode(l) as Map<String, dynamic>)
        .where((r) => r['kind'] == kind && r['key'] == key)
        .length;

    test('overlapping flushes send each entry once, ack journaled once',
        () async {
      final lines = <String>[];
      final outbox = outboxOn(lines);
      await outbox.enqueue('q', 'sealed-1', 'k1');
      await outbox.enqueue('q', 'sealed-2', 'k2');

      final gate = Completer<void>();
      final sentKeys = <String>[];
      Future<bool> slowSender(String queue, String payload, String key) async {
        sentKeys.add(key);
        await gate.future;
        return true;
      }

      final first = outbox.flush(slowSender);
      final second = outbox.flush(slowSender);
      gate.complete();

      expect(await first, (2, 0, 0));
      // Second pass runs after the first and sees an empty pending map.
      expect(await second, (0, 0, 0));
      expect(sentKeys, ['k1', 'k2']);
      expect(journalCount(lines, 'ack', 'k1'), 1);
      expect(journalCount(lines, 'ack', 'k2'), 1);
      expect(outbox.pending, isEmpty);
    });

    test('overlapping failing flushes count one attempt per pass, '
        'dead-letter once without crashing', () async {
      final lines = <String>[];
      final outbox = outboxOn(lines, maxAttempts: 2);
      await outbox.enqueue('q', 'sealed-1', 'k1');

      final gate = Completer<void>();
      var calls = 0;
      Future<bool> failingSender(
          String queue, String payload, String key) async {
        calls++;
        await gate.future;
        return false;
      }

      final first = outbox.flush(failingSender);
      final second = outbox.flush(failingSender);
      gate.complete();

      expect(await first, (0, 1, 0));
      expect(await second, (0, 0, 1));
      expect(calls, 2);
      expect(journalCount(lines, 'attempt', 'k1'), 2);
      expect(journalCount(lines, 'dead', 'k1'), 1);
      expect(outbox.dead.keys, ['k1']);
      expect(outbox.dead['k1']!.attempts, 2);
    });

    test('a throwing pass reaches only its caller; queued pass still runs',
        () async {
      final lines = <String>[];
      var failAppend = false;
      final outbox = DurableOutbox((
        read: () => List.of(lines),
        append: (line) async {
          if (failAppend) throw StateError('store unavailable');
          lines.add(line);
        },
      ));
      await outbox.enqueue('q', 'sealed-1', 'k1');

      final gate = Completer<void>();
      final first = outbox.flush((q, p, k) async {
        await gate.future;
        return true;
      });
      final second = outbox.flush((q, p, k) async {
        failAppend = false;
        return true;
      });
      failAppend = true;
      gate.complete();

      await expectLater(first, throwsStateError);
      // Entry was never acked (journal write failed), so the queued
      // pass retries it and succeeds; nothing is lost or stuck.
      expect(await second, (1, 0, 0));
      expect(outbox.pending, isEmpty);
      expect(journalCount(lines, 'ack', 'k1'), 1);
    });

    test('enqueue during a flush is attempted by the next pass, not lost',
        () async {
      final lines = <String>[];
      final outbox = outboxOn(lines);
      await outbox.enqueue('q', 'sealed-1', 'k1');

      final first = outbox.flush((q, p, k) async {
        // Enqueue mid-pass, after the pass snapshot was taken.
        await outbox.enqueue('q', 'sealed-2', 'k2');
        return true;
      });

      expect(await first, (1, 0, 0));
      expect(outbox.pending.keys, ['k2']);
      expect(await outbox.flush((q, p, k) async => true), (1, 0, 0));
      expect(outbox.pending, isEmpty);
    });
  });
}
