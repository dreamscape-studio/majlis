// Dead-letter abandon: user permanently discards a dead envelope
// (permanent-refusal escape hatch). Journal-persisted, id stays done
// (no resurrection), no bubble is ever faked for an abandoned
// message, and only dead letters can be abandoned.
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/chat/chat_controller.dart';
import 'package:majlis_app/features/chat/outbox.dart';
import 'package:majlis_app/features/chat/relay_transport.dart';
import 'package:majlis_app/features/chat/sealed_envelope.dart';

class _RefusingTransport implements RelayTransport {
  @override
  Future<RelayMessage> enqueue(
    String queue,
    String payload, {
    String? idempotencyKey,
  }) async {
    throw RelayTransportException(
      'PAYLOAD_TOO_LARGE',
      'too large',
      retryable: false,
    );
  }

  @override
  Future<List<RelayMessage>> poll(String queue, {int maxBatch = 50}) async =>
      const [];

  @override
  Future<void> ack(String queue, List<String> ids) async {}
}

void main() {
  group('dead-letter abandon', () {
    late List<String> lines;
    late DurableOutbox outbox;
    late ChatController controller;

    setUp(() {
      lines = <String>[];
      outbox = DurableOutbox((
        read: () => List.of(lines),
        append: (line) async => lines.add(line),
      ), maxAttempts: 1);
      final identity = DeviceIdentity.generate();
      controller = ChatController(
        transport: _RefusingTransport(),
        identity: identity,
        peerPublicKeyB64: identity.publicKeyB64,
        myQueue: 'me',
        peerQueue: 'peer',
        outbox: outbox,
        idGenerator: () => 'env-abandon-1',
      );
    });

    Future<String> deadLetterOne() async {
      await expectLater(controller.send('hello'), throwsStateError);
      expect(controller.deadLetterIds, ['env-abandon-1']);
      expect(controller.deadLetterFailure('env-abandon-1')?.permanent, isTrue);
      return 'env-abandon-1';
    }

    test('abandon drops dead letter, no bubble, reason cleared', () async {
      final id = await deadLetterOne();
      expect(await controller.abandonDeadLetter(id), isTrue);
      expect(controller.deadLetterIds, isEmpty);
      expect(outbox.pending, isEmpty);
      expect(outbox.dead, isEmpty);
      expect(controller.messages, isEmpty);
      expect(controller.deadLetterFailure(id), isNull);
      // Poll reconcile must not mistake absence for acceptance.
      await controller.poll();
      expect(controller.messages, isEmpty);
    });

    test('abandon survives restart and id cannot be resurrected', () async {
      final id = await deadLetterOne();
      expect(await controller.abandonDeadLetter(id), isTrue);
      final restarted = DurableOutbox((
        read: () => List.of(lines),
        append: (line) async => lines.add(line),
      ), maxAttempts: 1);
      expect(restarted.dead, isEmpty);
      expect(restarted.pending, isEmpty);
      expect(await restarted.enqueue('peer', 'payload', id), isFalse);
      expect(restarted.pending, isEmpty);
    });

    test('unknown, pending, or already-abandoned id is a no-op', () async {
      final id = await deadLetterOne();
      final journalBefore = lines.length;
      expect(await controller.abandonDeadLetter('nope'), isFalse);
      expect(lines.length, journalBefore);
      expect(await controller.abandonDeadLetter(id), isTrue);
      expect(await controller.abandonDeadLetter(id), isFalse);
      // A pending (still retrying) entry is never silently dropped.
      expect(await outbox.enqueue('peer', 'payload', 'env-pending'), isTrue);
      expect(await outbox.abandon('env-pending'), isFalse);
      expect(outbox.pending.containsKey('env-pending'), isTrue);
    });

    test('journal failure is recorded until discard or requeue', () async {
      // Controller-level surfacing: the throw still propagates and
      // the entry stays dead, but the failure is held on the
      // controller so a later screen can show it even if the
      // confirming screen was already disposed.
      final failLines = <String>[];
      var failAbandon = true;
      final identity = DeviceIdentity.generate();
      final failingController = ChatController(
        transport: _RefusingTransport(),
        identity: identity,
        peerPublicKeyB64: identity.publicKeyB64,
        myQueue: 'me',
        peerQueue: 'peer',
        outbox: DurableOutbox((
          read: () => List.of(failLines),
          append: (line) async {
            if (failAbandon && line.contains('"abandon"')) {
              throw StateError('disk full');
            }
            failLines.add(line);
          },
        ), maxAttempts: 1),
        idGenerator: () => 'env-abandon-fail',
      );
      await expectLater(failingController.send('hello'), throwsStateError);
      expect(failingController.hasAbandonFailure, isFalse);
      await expectLater(failingController.abandonDeadLetter('env-abandon-fail'), throwsStateError);
      expect(failingController.deadLetterIds, ['env-abandon-fail']);
      expect(failingController.hasAbandonFailure, isTrue);

      // Store recovers: a successful discard clears the record.
      failAbandon = false;
      expect(await failingController.abandonDeadLetter('env-abandon-fail'), isTrue);
      expect(failingController.hasAbandonFailure, isFalse);
      expect(failingController.deadLetterIds, isEmpty);
    });

    test('requeue clears recorded discard failure, even re-dead', () async {
      // Failed discard, then the user retries instead: the requeue
      // supersedes the discard failure, and the letter dead-lettering
      // again must not resurrect the stale discard notice.
      final failLines = <String>[];
      final identity = DeviceIdentity.generate();
      final failingController = ChatController(
        transport: _RefusingTransport(),
        identity: identity,
        peerPublicKeyB64: identity.publicKeyB64,
        myQueue: 'me',
        peerQueue: 'peer',
        outbox: DurableOutbox((
          read: () => List.of(failLines),
          append: (line) async {
            if (line.contains('"abandon"')) {
              throw StateError('disk full');
            }
            failLines.add(line);
          },
        ), maxAttempts: 1),
        idGenerator: () => 'env-abandon-requeue',
      );
      await expectLater(failingController.send('hello'), throwsStateError);
      await expectLater(failingController.abandonDeadLetter('env-abandon-requeue'), throwsStateError);
      expect(failingController.hasAbandonFailure, isTrue);

      // Relay still refuses: retry requeues, fails, dead-letters
      // again — discard failure stays cleared throughout.
      expect(
        await failingController.retryDeadLetter('env-abandon-requeue'),
        isFalse,
      );
      expect(failingController.deadLetterIds, ['env-abandon-requeue']);
      expect(failingController.hasAbandonFailure, isFalse);
    });

    test('multi-letter aggregate clears only when last failure goes',
        () async {
      // Two letters, both confirmed discards journal-fail. Resolving
      // one (discard succeeds) must keep the aggregate up for the
      // other; resolving the other (retry requeues, re-dead-letters)
      // clears it without resurrecting the stale discard notice.
      final failLines = <String>[];
      var failAbandon = true;
      var next = 0;
      final identity = DeviceIdentity.generate();
      final multi = ChatController(
        transport: _RefusingTransport(),
        identity: identity,
        peerPublicKeyB64: identity.publicKeyB64,
        myQueue: 'me',
        peerQueue: 'peer',
        outbox: DurableOutbox((
          read: () => List.of(failLines),
          append: (line) async {
            if (failAbandon && line.contains('"abandon"')) {
              throw StateError('disk full');
            }
            failLines.add(line);
          },
        ), maxAttempts: 1),
        idGenerator: () => 'env-multi-${++next}',
      );
      await expectLater(multi.send('one'), throwsStateError);
      await expectLater(multi.send('two'), throwsStateError);
      expect(multi.deadLetterIds, ['env-multi-1', 'env-multi-2']);
      expect(multi.abandonFailureIds, isEmpty);

      for (final id in ['env-multi-1', 'env-multi-2']) {
        await expectLater(multi.abandonDeadLetter(id), throwsStateError);
      }
      expect(multi.abandonFailureIds, ['env-multi-1', 'env-multi-2']);
      expect(multi.hasAbandonFailure, isTrue);
      expect(multi.deadLetterIds, ['env-multi-1', 'env-multi-2']);

      // Store recovers for discards: resolving letter 1 leaves
      // letter 2's failure standing.
      failAbandon = false;
      expect(await multi.abandonDeadLetter('env-multi-1'), isTrue);
      expect(multi.abandonFailureIds, ['env-multi-2']);
      expect(multi.hasAbandonFailure, isTrue);

      // Retry letter 2 instead: requeue supersedes its discard
      // failure, and re-dead-lettering does not resurrect it.
      expect(await multi.retryDeadLetter('env-multi-2'), isFalse);
      expect(multi.deadLetterIds, ['env-multi-2']);
      expect(multi.abandonFailureIds, isEmpty);
      expect(multi.hasAbandonFailure, isFalse);
    });

    test('failed journal append leaves entry dead, not lost', () async {
      final id = await deadLetterOne();
      final failing = DurableOutbox((
        read: () => List.of(lines),
        append: (_) async => throw StateError('disk full'),
      ), maxAttempts: 1);
      await expectLater(failing.abandon(id), throwsStateError);
      expect(failing.dead.containsKey(id), isTrue);
    });
  });
}
