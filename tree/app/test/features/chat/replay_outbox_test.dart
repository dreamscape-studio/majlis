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
    test('replay dropped across restart', () {
      final lines = <String>[];
      LineStore store() => (
        read: () => List.of(lines),
        append: lines.add,
        rewrite: (next) => lines
          ..clear()
          ..addAll(next),
      );
      final first = SeenIdJournal(store(), hash);
      expect(first.checkAndRecord('m1', 100), isTrue);
      expect(first.checkAndRecord('m1', 101), isFalse);
      final restarted = SeenIdJournal(store(), hash);
      expect(restarted.checkAndRecord('m1', 102), isFalse);
      expect(restarted.checkAndRecord('m2', 103), isTrue);
    });

    test('planted tamper fails closed', () {
      final lines = <String>[];
      final journal = SeenIdJournal((
        read: () => List.of(lines),
        append: lines.add,
        rewrite: (next) => lines
          ..clear()
          ..addAll(next),
      ), hash);
      journal.checkAndRecord('m1', 100);
      lines[0] = lines[0].replaceAll('"m1"', '"evil"');
      expect(
        () => SeenIdJournal((
          read: () => List.of(lines),
          append: lines.add,
          rewrite: (next) {},
        ), hash),
        throwsA(isA<ReplayJournalCorrupt>()),
      );
    });

    test('hostile envelope id cannot corrupt the journal', () {
      final lines = <String>[];
      LineStore store() => (
        read: () => List.of(lines),
        append: lines.add,
        rewrite: (next) => lines
          ..clear()
          ..addAll(next),
      );
      final journal = SeenIdJournal(store(), hash);
      const hostile = 'x","hash":"forged\n{"id":"y';
      expect(journal.checkAndRecord(hostile, 100), isTrue);
      final restarted = SeenIdJournal(store(), hash);
      expect(restarted.checkAndRecord(hostile, 101), isFalse);
      expect(restarted.checkAndRecord('y', 102), isTrue);
    });

    test('planted truncation fails closed', () {
      expect(
        () => SeenIdJournal((
          read: () => ['{"id":"m1","at_ms":'],
          append: (_) {},
          rewrite: (_) {},
        ), hash),
        throwsA(isA<ReplayJournalCorrupt>()),
      );
    });
  });

  group('DurableOutbox', () {
    test('persist, dedupe, ack, restart resume', () async {
      final lines = <String>[];
      OutboxStore store() => (read: () => List.of(lines), append: lines.add);
      final outbox = DurableOutbox(store());
      expect(outbox.enqueue('q', 'payload', 'k1'), isTrue);
      expect(outbox.enqueue('q', 'payload', 'k1'), isFalse);
      final restarted = DurableOutbox(store());
      expect(restarted.pending.keys, ['k1']);
      final result = await restarted.flush((q, p, k) async => true);
      expect(result, (1, 0, 0));
      expect(DurableOutbox(store()).pending, isEmpty);
      expect(DurableOutbox(store()).enqueue('q', 'payload', 'k1'), isFalse);
    });

    test('failures retry then dead-letter', () async {
      final lines = <String>[];
      final outbox = DurableOutbox((
        read: () => List.of(lines),
        append: lines.add,
      ), maxAttempts: 2);
      outbox.enqueue('q', 'payload', 'k1');
      expect(await outbox.flush((q, p, k) async => false), (0, 1, 0));
      expect(await outbox.flush((q, p, k) async => false), (0, 0, 1));
      expect(outbox.dead.keys, ['k1']);
      expect(DurableOutbox.backoffMs(1), 1000);
      expect(DurableOutbox.backoffMs(20), 60000);
    });

    test('planted corruption fails closed', () {
      expect(
        () => DurableOutbox((read: () => ['not json'], append: (_) {})),
        throwsA(isA<FormatException>()),
      );
    });
  });
}
