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
        (read: () => List.of(lines), append: lines.add),
        policy: const DeadLetterPolicy(maxAttempts: 1),
      );
      outbox.enqueue('q', 'payload', 'k1');
      expect(await outbox.flush((q, p, k) async => false), (0, 0, 1));
      expect(outbox.dead.keys, ['k1']);
      expect(outbox.pending, isEmpty);
      // Dead state survives restart; key stays deduped.
      final restarted = DurableOutbox((
        read: () => List.of(lines),
        append: lines.add,
      ));
      expect(restarted.dead.keys, ['k1']);
      expect(restarted.enqueue('q', 'payload', 'k1'), isFalse);
    });

    test('explicit policy wins over legacy maxAttempts', () async {
      final lines = <String>[];
      final outbox = DurableOutbox(
        (read: () => List.of(lines), append: lines.add),
        maxAttempts: 99,
        policy: const DeadLetterPolicy(maxAttempts: 2),
      );
      expect(outbox.maxAttempts, 2);
      outbox.enqueue('q', 'payload', 'k1');
      expect(await outbox.flush((q, p, k) async => false), (0, 1, 0));
      expect(await outbox.flush((q, p, k) async => false), (0, 0, 1));
    });

    test('legacy maxAttempts shorthand still works', () {
      final outbox = DurableOutbox(
        (read: () => <String>[], append: (_) {}),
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
}
