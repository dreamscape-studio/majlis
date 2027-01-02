import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/chat/crypto_primitives.dart';
import 'package:majlis_app/features/chat/outbox.dart';
import 'package:majlis_app/features/chat/replay_guard.dart';

String hash(String s) =>
    sha256(utf8.encode(s))
        .map((b) => b.toRadixString(16).padLeft(2, '0'))
        .join();

void main() {
  group('SeenIdJournal', () {
    test('replay dropped across restart', () async {
      final lines = <String>[];
      LineStore store() => (
        read: () => List.of(lines),
        append: (line) async => lines.add(line),
        rewrite: (next) async => lines
          ..clear()
          ..addAll(next),
      );
      final first = SeenIdJournal(store(), hash);
      expect(await first.checkAndRecord('m1', 100), isTrue);
      expect(await first.checkAndRecord('m1', 101), isFalse);
      final restarted = SeenIdJournal(store(), hash);
      expect(await restarted.checkAndRecord('m1', 102), isFalse);
      expect(await restarted.checkAndRecord('m2', 103), isTrue);
    });

    test('planted tamper fails closed', () async {
      final lines = <String>[];
      final journal = SeenIdJournal((
        read: () => List.of(lines),
        append: (line) async => lines.add(line),
        rewrite: (next) async => lines
          ..clear()
          ..addAll(next),
      ), hash);
      await journal.checkAndRecord('m1', 100);
      // Journal lines store the hashed id; tampering with the
      // recorded timestamp breaks the chain hash.
      lines[0] = lines[0].replaceAll('"at_ms":100', '"at_ms":101');
      expect(
        () => SeenIdJournal((
          read: () => List.of(lines),
          append: (line) async => lines.add(line),
          rewrite: (next) async {},
        ), hash),
        throwsA(isA<ReplayJournalCorrupt>()),
      );
    });

    test('compaction failure after durable append does not fail '
        'the record or double-count dropped', () async {
      final lines = <String>[];
      var failRewrite = true;
      LineStore store() => (
        read: () => List.of(lines),
        append: (line) async => lines.add(line),
        rewrite: (next) async {
          if (failRewrite) throw StateError('disk full');
          lines
            ..clear()
            ..addAll(next);
        },
      );
      final journal = SeenIdJournal(store(), hash, cap: 2);
      expect(await journal.checkAndRecord('a', 100), isTrue);
      expect(await journal.checkAndRecord('b', 101), isTrue);
      // Third record crosses the cap; compaction rewrite fails,
      // but the append is durable so the record still counts.
      expect(await journal.checkAndRecord('c', 102), isTrue);
      expect(journal.dropped, 0);
      expect(await journal.checkAndRecord('c', 103), isFalse);
      // Store recovers: the next record retries compaction and
      // dropped is counted once, not once per attempt.
      failRewrite = false;
      expect(await journal.checkAndRecord('d', 104), isTrue);
      expect(journal.dropped, 2);
      final restarted = SeenIdJournal(store(), hash, cap: 2);
      expect(await restarted.checkAndRecord('c', 105), isFalse);
      expect(await restarted.checkAndRecord('d', 106), isFalse);
      expect(await restarted.checkAndRecord('a', 107), isTrue);
    });

    test('hostile envelope id cannot corrupt the journal', () async {
      final lines = <String>[];
      LineStore store() => (
        read: () => List.of(lines),
        append: (line) async => lines.add(line),
        rewrite: (next) async => lines
          ..clear()
          ..addAll(next),
      );
      final journal = SeenIdJournal(store(), hash);
      const hostile = 'x","hash":"forged\n{"id":"y';
      expect(await journal.checkAndRecord(hostile, 100), isTrue);
      final restarted = SeenIdJournal(store(), hash);
      expect(await restarted.checkAndRecord(hostile, 101), isFalse);
      expect(await restarted.checkAndRecord('y', 102), isTrue);
    });

    test('planted truncation fails closed', () async {
      expect(
        () => SeenIdJournal((
          read: () => ['{"id":"m1","at_ms":'],
          append: (_) async {},
          rewrite: (_) async {},
        ), hash),
        throwsA(isA<ReplayJournalCorrupt>()),
      );
    });
  });

  group('DurableOutbox', () {
    test('persist, dedupe, ack, restart resume', () async {
      final lines = <String>[];
      OutboxStore store() => (read: () => List.of(lines), append: (line) async => lines.add(line));
      final outbox = DurableOutbox(store());
      expect(await outbox.enqueue('q', 'payload', 'k1'), isTrue);
      expect(await outbox.enqueue('q', 'payload', 'k1'), isFalse);
      final restarted = DurableOutbox(store());
      expect(restarted.pending.keys, ['k1']);
      final result = await restarted.flush((q, p, k) async => true);
      expect(result, (1, 0, 0));
      expect(DurableOutbox(store()).pending, isEmpty);
      expect(await DurableOutbox(store()).enqueue('q', 'payload', 'k1'), isFalse);
    });

    test('failures retry then dead-letter', () async {
      final lines = <String>[];
      final outbox = DurableOutbox((
        read: () => List.of(lines),
        append: (line) async => lines.add(line),
      ), maxAttempts: 2);
      await outbox.enqueue('q', 'payload', 'k1');
      expect(await outbox.flush((q, p, k) async => false), (0, 1, 0));
      expect(await outbox.flush((q, p, k) async => false), (0, 0, 1));
      expect(outbox.dead.keys, ['k1']);
      expect(DurableOutbox.backoffMs(1), 1000);
      expect(DurableOutbox.backoffMs(20), 60000);
    });

    test('planted corruption fails closed', () async {
      expect(
        () => DurableOutbox((read: () => ['not json'], append: (_) async {})),
        throwsA(isA<FormatException>()),
      );
    });
  });
}
