import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/chat/outbox.dart';

void main() {
  group('DeadLetterPolicy', () {
    test('default preserves historical budget and backoff', () {
      const policy = DeadLetterPolicy();
      expect(policy.maxAttempts, 5);
      expect(policy.shouldDeadLetter(4), isFalse);
      expect(policy.shouldDeadLetter(5), isTrue);
      expect(policy.backoffMs(1), 1000);
      expect(policy.backoffMs(2), 2000);
      expect(policy.backoffMs(20), 60000);
    });

    test('custom policy drives outbox dead-lettering', () async {
      final lines = <String>[];
      final outbox = DurableOutbox(
        (read: () => List.of(lines), append: (line) async => lines.add(line)),
        policy: const DeadLetterPolicy(maxAttempts: 1),
      );
      await outbox.enqueue('q', 'payload', 'k1');
      expect(await outbox.flush((q, p, k) async => false), (0, 0, 1));
      expect(outbox.dead.keys, ['k1']);
      expect(outbox.pending, isEmpty);
      // Dead state survives restart; key stays deduped.
      final restarted = DurableOutbox((
        read: () => List.of(lines),
        append: (line) async => lines.add(line),
      ));
      expect(restarted.dead.keys, ['k1']);
      expect(await restarted.enqueue('q', 'payload', 'k1'), isFalse);
    });

    test('explicit policy wins over legacy maxAttempts', () async {
      final lines = <String>[];
      final outbox = DurableOutbox(
        (read: () => List.of(lines), append: (line) async => lines.add(line)),
        maxAttempts: 99,
        policy: const DeadLetterPolicy(maxAttempts: 2),
      );
      expect(outbox.maxAttempts, 2);
      await outbox.enqueue('q', 'payload', 'k1');
      expect(await outbox.flush((q, p, k) async => false), (0, 1, 0));
      expect(await outbox.flush((q, p, k) async => false), (0, 0, 1));
    });

    test('legacy maxAttempts shorthand still works', () {
      final outbox = DurableOutbox(
        (read: () => <String>[], append: (_) async {}),
        maxAttempts: 3,
      );
      expect(outbox.policy.maxAttempts, 3);
      expect(outbox.maxAttempts, 3);
    });

    test('cap crossover and static custom backoff', () {
      const policy = DeadLetterPolicy();
      expect(policy.backoffMs(6), 32000);
      expect(policy.backoffMs(7), 60000);
      expect(DurableOutbox.backoffMs(3, base: 500, cap: 3000), 2000);
      expect(DurableOutbox.backoffMs(9, base: 500, cap: 3000), 3000);
    });

    test('invalid policy values trip asserts', () {
      expect(
        () => DeadLetterPolicy(maxAttempts: 0),
        throwsA(isA<AssertionError>()),
      );
      expect(
        () => DeadLetterPolicy(backoffBaseMs: -1),
        throwsA(isA<AssertionError>()),
      );
      expect(
        () => DeadLetterPolicy(backoffBaseMs: 2000, backoffCapMs: 1000),
        throwsA(isA<AssertionError>()),
      );
    });

    test('custom backoff base and cap', () {
      const policy = DeadLetterPolicy(backoffBaseMs: 500, backoffCapMs: 3000);
      expect(policy.backoffMs(1), 500);
      expect(policy.backoffMs(2), 1000);
      expect(policy.backoffMs(3), 2000);
      expect(policy.backoffMs(4), 3000);
      expect(policy.backoffMs(0), 500);
    });
  });

  group('DurableOutbox.requeue', () {
    // Outbox whose single entry k1 is already dead-lettered.
    Future<(List<String>, DurableOutbox)> deadOutbox({
      int maxAttempts = 2,
    }) async {
      final lines = <String>[];
      final outbox = DurableOutbox(
        (read: () => List.of(lines), append: (line) async => lines.add(line)),
        policy: DeadLetterPolicy(maxAttempts: maxAttempts),
      );
      await outbox.enqueue('q', 'payload', 'k1');
      for (var i = 0; i < maxAttempts; i++) {
        await outbox.flush((q, p, k) async => false);
      }
      expect(outbox.dead.keys, ['k1']);
      return (lines, outbox);
    }

    test('dead entry requeues to pending with attempts reset', () async {
      final (lines, outbox) = await deadOutbox();
      expect(outbox.dead['k1']!.attempts, 2);
      expect(await outbox.requeue('k1'), isTrue);
      expect(outbox.dead, isEmpty);
      expect(outbox.pending.keys, ['k1']);
      expect(outbox.pending['k1']!.attempts, 0);
      expect(lines.last, contains('"kind":"requeue"'));
    });

    test('requeue survives restart replay dead to pending', () async {
      final (lines, outbox) = await deadOutbox();
      expect(await outbox.requeue('k1'), isTrue);
      final restarted = DurableOutbox((
        read: () => List.of(lines),
        append: (line) async => lines.add(line),
      ));
      expect(restarted.dead, isEmpty);
      expect(restarted.pending.keys, ['k1']);
      expect(restarted.pending['k1']!.attempts, 0);
      expect(restarted.pending['k1']!.queue, 'q');
      expect(restarted.pending['k1']!.payload, 'payload');
    });

    test('unknown pending and done keys return false, no journal write',
        () async {
      final lines = <String>[];
      final outbox = DurableOutbox(
        (read: () => List.of(lines), append: (line) async => lines.add(line)),
        policy: const DeadLetterPolicy(maxAttempts: 1),
      );
      await outbox.enqueue('q', 'payload', 'pending-key');
      await outbox.enqueue('q', 'payload', 'done-key');
      await outbox.flush((q, p, k) async => k == 'done-key');
      // pending-key failed once at maxAttempts 1, so it is dead; add a
      // genuinely pending entry after the flush.
      await outbox.enqueue('q', 'payload', 'still-pending');
      final journalLength = lines.length;
      expect(await outbox.requeue('no-such-key'), isFalse);
      expect(await outbox.requeue('still-pending'), isFalse);
      expect(await outbox.requeue('done-key'), isFalse);
      expect(lines.length, journalLength);
      expect(outbox.pending.keys, ['still-pending']);
      expect(outbox.dead.keys, ['pending-key']);
    });

    test('duplicate enqueue blocked while dead pending and done', () async {
      final (lines, outbox) = await deadOutbox(maxAttempts: 1);
      expect(await outbox.enqueue('q', 'payload', 'k1'), isFalse); // dead
      expect(await outbox.requeue('k1'), isTrue);
      expect(await outbox.enqueue('q', 'payload', 'k1'), isFalse); // pending
      expect(await outbox.flush((q, p, k) async => true), (1, 0, 0));
      expect(await outbox.enqueue('q', 'payload', 'k1'), isFalse); // done
      final restarted = DurableOutbox((
        read: () => List.of(lines),
        append: (line) async => lines.add(line),
      ));
      expect(await restarted.enqueue('q', 'payload', 'k1'), isFalse);
    });

    test('flush after requeue can ack and stays done after restart',
        () async {
      final (lines, outbox) = await deadOutbox(maxAttempts: 1);
      expect(await outbox.requeue('k1'), isTrue);
      expect(await outbox.flush((q, p, k) async => true), (1, 0, 0));
      expect(outbox.pending, isEmpty);
      expect(outbox.dead, isEmpty);
      expect(await outbox.requeue('k1'), isFalse);
      final restarted = DurableOutbox((
        read: () => List.of(lines),
        append: (line) async => lines.add(line),
      ));
      expect(restarted.pending, isEmpty);
      expect(restarted.dead, isEmpty);
      expect(await restarted.requeue('k1'), isFalse);
    });

    test('requeue grants a full fresh attempt budget', () async {
      final (_, outbox) = await deadOutbox();
      expect(await outbox.requeue('k1'), isTrue);
      expect(await outbox.flush((q, p, k) async => false), (0, 1, 0));
      expect(outbox.pending['k1']!.attempts, 1);
      expect(await outbox.flush((q, p, k) async => false), (0, 0, 1));
      expect(outbox.dead.keys, ['k1']);
    });

    test('failed journal append leaves entry dead', () async {
      final (lines, _) = await deadOutbox(maxAttempts: 1);
      final outbox = DurableOutbox((
        read: () => List.of(lines),
        append: (line) async {
          if (line.contains('"requeue"')) throw StateError('disk full');
          lines.add(line);
        },
      ));
      await expectLater(outbox.requeue('k1'), throwsStateError);
      expect(outbox.dead.keys, ['k1']);
      expect(outbox.pending, isEmpty);
    });

    test('journal failure mid-retry leaves pending, attempts unmutated',
        () async {
      final (lines, _) = await deadOutbox(maxAttempts: 1);
      var failAttemptAppend = true;
      final outbox = DurableOutbox(
        (
          read: () => List.of(lines),
          append: (line) async {
            if (failAttemptAppend && line.contains('"attempt"')) {
              throw StateError('disk full');
            }
            lines.add(line);
          },
        ),
        maxAttempts: 1,
      );
      expect(await outbox.requeue('k1'), isTrue);
      // Relay refuses, then journaling the attempt throws: the entry
      // is stranded pending (not dead, not acked) and its in-memory
      // attempt count still matches the journal a restart replays.
      await expectLater(
        outbox.flush((q, p, k) async => false),
        throwsStateError,
      );
      expect(outbox.dead, isEmpty);
      expect(outbox.pending.keys, ['k1']);
      expect(outbox.pending['k1']!.attempts, 0);
      final restarted = DurableOutbox((
        read: () => List.of(lines),
        append: (line) async => lines.add(line),
      ), maxAttempts: 1);
      expect(restarted.pending['k1']!.attempts, 0);
      // Store recovers: the next flush dead-letters it for real.
      failAttemptAppend = false;
      expect(await outbox.flush((q, p, k) async => false), (0, 0, 1));
      expect(outbox.dead.keys, ['k1']);
    });
  });
}
