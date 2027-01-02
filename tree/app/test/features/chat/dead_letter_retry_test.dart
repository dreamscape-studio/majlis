// Dead-letter retry wiring: ChatController.retryDeadLetter requeues a
// dead envelope and flushes it through the transport; unknown ids and
// repeat failures never lose the entry or fake a bubble.
import 'dart:async';

import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/chat/chat_controller.dart';
import 'package:majlis_app/features/chat/outbox.dart';
import 'package:majlis_app/features/chat/replay_guard.dart';
import 'package:majlis_app/features/chat/relay_transport.dart';
import 'package:majlis_app/features/chat/sealed_envelope.dart';

class _FlakyTransport implements RelayTransport {
  bool accepting = false;
  String failureCode = 'NETWORK';
  bool failureRetryable = true;
  bool throwUnknown = false;
  final List<String> storedKeys = [];

  @override
  Future<RelayMessage> enqueue(
    String queue,
    String payload, {
    String? idempotencyKey,
  }) async {
    if (throwUnknown) throw StateError('boom');
    if (!accepting) {
      throw RelayTransportException(
        failureCode,
        'down',
        retryable: failureRetryable,
      );
    }
    storedKeys.add(idempotencyKey ?? '');
    return RelayMessage(
      id: 'relay-$idempotencyKey',
      queue: queue,
      payload: payload,
      seq: storedKeys.length,
      enqueuedAtMs: 0,
      deliveries: 1,
    );
  }

  @override
  Future<List<RelayMessage>> poll(String queue, {int maxBatch = 50}) async =>
      const [];

  @override
  Future<void> ack(String queue, List<String> ids) async {}
}

void main() {
  group('dead-letter retry wiring', () {
    late _FlakyTransport transport;
    late DurableOutbox outbox;
    late ChatController controller;
    late List<String> journalLines;
    var idCounter = 0;

    setUp(() {
      transport = _FlakyTransport();
      journalLines = <String>[];
      outbox = DurableOutbox(
        (read: () => List.of(journalLines), append: (line) async => journalLines.add(line)),
        maxAttempts: 1,
      );
      final identity = DeviceIdentity.generate();
      controller = ChatController(
        transport: transport,
        identity: identity,
        peerPublicKeyB64: identity.publicKeyB64,
        myQueue: 'me',
        peerQueue: 'peer',
        outbox: outbox,
        idGenerator: () => 'env-${idCounter++}',
      );
    });

    Future<String> deadLetterOne() async {
      // send() flushes once; maxAttempts 1 dead-letters on that failure.
      await expectLater(controller.send('hello'), throwsStateError);
      expect(controller.deadLetterIds, hasLength(1));
      return controller.deadLetterIds.single;
    }

    test('retry sends dead envelope once relay accepts', () async {
      final id = await deadLetterOne();
      transport.accepting = true;
      expect(await controller.retryDeadLetter(id), isTrue);
      expect(transport.storedKeys, [id]);
      expect(controller.deadLetterIds, isEmpty);
      expect(outbox.pending, isEmpty);
      // Peer-mode bubble finalized from the record captured at
      // compose time, only after real relay acceptance.
      expect(controller.messages, hasLength(1));
      final bubble = controller.messages.single;
      expect(bubble.id, id);
      expect(bubble.text, 'hello');
      expect(bubble.direction, ChatDirection.outgoing);
      expect(bubble.relaySeq, 1);
      expect(controller.deadLetterFailure(id), isNull);
    });

    test('seen-journal failure during reconcile keeps the record '
        'and shows no bubble; a later poll finalizes', () async {
      final seenLines = <String>[];
      var failSeen = true;
      final seenJournal = SeenIdJournal((
        read: () => List.of(seenLines),
        append: (line) async {
          if (failSeen) throw StateError('disk full');
          seenLines.add(line);
        },
        rewrite: (next) async => seenLines
          ..clear()
          ..addAll(next),
      ), (input) => input.padRight(64, '0').substring(0, 64));
      final identity = DeviceIdentity.generate();
      final seenController = ChatController(
        transport: transport,
        identity: identity,
        peerPublicKeyB64: identity.publicKeyB64,
        myQueue: 'me',
        peerQueue: 'peer',
        outbox: outbox,
        seenJournal: seenJournal,
        idGenerator: () => 'env-seen-fail',
      );
      transport.accepting = true;
      // Relay accepts, but recording the seen id fails: send
      // reports failure, no bubble is finalized, and the
      // envelope is neither pending nor dead.
      await expectLater(seenController.send('hello'), throwsStateError);
      expect(transport.storedKeys, ['env-seen-fail']);
      expect(seenController.messages, isEmpty);
      expect(outbox.pending, isEmpty);
      expect(seenController.deadLetterIds, isEmpty);
      // Store recovers: the next poll reconciles the retained
      // record into its bubble and records the seen id.
      failSeen = false;
      await seenController.poll();
      expect(seenController.messages, hasLength(1));
      expect(seenController.messages.single.text, 'hello');
      expect(seenLines, hasLength(1));
    });

    test('unknown or already-sent id returns false, stores nothing',
        () async {
      final id = await deadLetterOne();
      expect(await controller.retryDeadLetter('nope'), isFalse);
      transport.accepting = true;
      expect(await controller.retryDeadLetter(id), isTrue);
      expect(await controller.retryDeadLetter(id), isFalse);
      expect(transport.storedKeys, [id]);
    });

    test('repeat failure keeps entry, dead again at maxAttempts 1',
        () async {
      final id = await deadLetterOne();
      expect(await controller.retryDeadLetter(id), isFalse);
      expect(controller.deadLetterIds, [id]);
      expect(transport.storedKeys, isEmpty);
      // Still recoverable afterwards.
      transport.accepting = true;
      expect(await controller.retryDeadLetter(id), isTrue);
      expect(transport.storedKeys, [id]);
    });

    test('concurrent pass delivering first still reports retry success',
        () async {
      final id = await deadLetterOne();
      transport.accepting = true;
      // A gated first pass on a dummy entry holds the flush
      // queue; the occupying pass queued behind it snapshots
      // after the retry requeues (journal appends are async, so
      // the requeue must land while both passes are queued), and
      // delivers the envelope before retry's own pass.
      await outbox.enqueue('peer', 'sealed-dummy', 'dummy-1');
      final gate = Completer<void>();
      final started = Completer<void>();
      final first = outbox.flush((q, p, k) async {
        if (!started.isCompleted) started.complete();
        await gate.future;
        await transport.enqueue(q, p, idempotencyKey: k);
        return true;
      });
      await started.future;
      final occupying = outbox.flush((q, p, k) async {
        await transport.enqueue(q, p, idempotencyKey: k);
        return true;
      });
      final retrying = controller.retryDeadLetter(id);
      while (!outbox.pending.containsKey(id)) {
        await Future<void>.delayed(Duration.zero);
      }
      gate.complete();
      expect(await first, (1, 0, 0)); // the dummy
      expect(await occupying, (1, 0, 0)); // the retried envelope
      expect(await retrying, isTrue);
      expect(transport.storedKeys, ['dummy-1', id]);
      expect(controller.deadLetterIds, isEmpty);
    });

    test('concurrent pass delivering first still reports send success',
        () async {
      transport.accepting = true;
      // Same queue shape as the retry case: gated dummy pass,
      // occupying pass queued behind it snapshots after the
      // send's async enqueue lands and delivers first.
      await outbox.enqueue('peer', 'sealed-dummy', 'dummy-1');
      final gate = Completer<void>();
      final started = Completer<void>();
      final first = outbox.flush((q, p, k) async {
        if (!started.isCompleted) started.complete();
        await gate.future;
        await transport.enqueue(q, p, idempotencyKey: k);
        return true;
      });
      await started.future;
      final occupying = outbox.flush((q, p, k) async {
        await transport.enqueue(q, p, idempotencyKey: k);
        return true;
      });
      final sending = controller.send('hello');
      while (outbox.pending.length < 2) {
        await Future<void>.delayed(Duration.zero);
      }
      gate.complete();
      expect(await first, (1, 0, 0)); // the dummy
      expect(await occupying, (1, 0, 0)); // the sent envelope
      final message = await sending;
      expect(message.relaySeq, isNull); // delivered by the other pass
      expect(transport.storedKeys, ['dummy-1', message.id]);
      expect(outbox.pending, isEmpty);
      expect(controller.messages, [message]);
    });

    test('flush passes also attempt other pending entries', () async {
      final id = await deadLetterOne();
      await outbox.enqueue('peer', 'sealed-other', 'other-1');
      transport.accepting = true;
      expect(await controller.retryDeadLetter(id), isTrue);
      expect(transport.storedKeys, containsAll([id, 'other-1']));
      expect(outbox.pending, isEmpty);
    });
    test('failure reason surfaced, updates on retry, no bubble yet',
        () async {
      final id = await deadLetterOne();
      var failure = controller.deadLetterFailure(id);
      expect(failure?.code, 'NETWORK');
      expect(failure?.retryable, isTrue);
      expect(failure?.permanent, isFalse);
      expect(controller.messages, isEmpty);

      transport.failureCode = 'PAYLOAD_TOO_LARGE';
      transport.failureRetryable = false;
      expect(await controller.retryDeadLetter(id), isFalse);
      failure = controller.deadLetterFailure(id);
      expect(failure?.code, 'PAYLOAD_TOO_LARGE');
      expect(failure?.permanent, isTrue);
      expect(controller.messages, isEmpty);
      expect(controller.deadLetterFailure('nope'), isNull);
    });

    test('flush-all delivery by a later send finalizes earlier bubble',
        () async {
      final id = await deadLetterOne();
      // Requeue without flushing, then a new send's flush delivers both.
      expect(await outbox.requeue(id), isTrue);
      transport.accepting = true;
      final second = await controller.send('second');
      expect(transport.storedKeys, containsAll([id, second.id]));
      expect(
        controller.messages.map((m) => m.text),
        containsAll(['hello', 'second']),
      );
      expect(controller.messages, hasLength(2));
    });

    test('loopback retry makes no outgoing bubble (poll path only)',
        () async {
      final loopTransport = _FlakyTransport();
      final loopLines = <String>[];
      final identity = DeviceIdentity.generate();
      final loop = ChatController(
        transport: loopTransport,
        identity: identity,
        peerPublicKeyB64: identity.publicKeyB64,
        myQueue: 'same',
        peerQueue: 'same',
        outbox: DurableOutbox(
          (read: () => List.of(loopLines), append: (line) async => loopLines.add(line)),
          maxAttempts: 1,
        ),
        idGenerator: () => 'env-loop',
      );
      await expectLater(loop.send('hello'), throwsStateError);
      expect(loop.deadLetterIds, ['env-loop']);
      loopTransport.accepting = true;
      expect(await loop.retryDeadLetter('env-loop'), isTrue);
      expect(loop.messages, isEmpty);
    });

    test('after restart retry delivers but bubble honestly absent',
        () async {
      final id = await deadLetterOne();
      // New controller over the same outbox: pending-outgoing record
      // and failure reason are per-controller in-memory state, exactly
      // what a restart loses (journal itself is covered elsewhere).
      final identity = DeviceIdentity.generate();
      final restarted = ChatController(
        transport: transport,
        identity: identity,
        peerPublicKeyB64: identity.publicKeyB64,
        myQueue: 'me',
        peerQueue: 'peer',
        outbox: outbox,
      );
      expect(restarted.deadLetterFailure(id), isNull);
      transport.accepting = true;
      expect(await restarted.retryDeadLetter(id), isTrue);
      expect(transport.storedKeys, [id]);
      expect(restarted.messages, isEmpty); // never faked
    });

    test('journal never contains plaintext', () async {
      final id = await deadLetterOne();
      transport.accepting = true;
      expect(await controller.retryDeadLetter(id), isTrue);
      expect(journalLines.join('\n'), isNot(contains('hello')));
    });

    test('concurrent peer sends return their own bubbles', () async {
      transport.accepting = true;
      final first = controller.send('one');
      final second = controller.send('two');
      final messages = await Future.wait([first, second]);
      expect(controller.messages, hasLength(2));
      for (final m in messages) {
        expect(controller.messages, contains(same(m)));
      }
      expect(messages.map((m) => m.text), ['one', 'two']);
    });

    test('duplicate envelope id throws, earlier record intact', () async {
      final id = await deadLetterOne();
      final dupIdentity = DeviceIdentity.generate();
      final dup = ChatController(
        transport: transport,
        identity: dupIdentity,
        peerPublicKeyB64: dupIdentity.publicKeyB64,
        myQueue: 'me',
        peerQueue: 'peer',
        outbox: outbox,
        idGenerator: () => id,
      );
      await expectLater(dup.send('impostor'), throwsStateError);
      transport.accepting = true;
      expect(await controller.retryDeadLetter(id), isTrue);
      expect(controller.messages.single.text, 'hello');
    });

    test('poll reconciles background-flush delivery into bubble',
        () async {
      final id = await deadLetterOne();
      expect(await outbox.requeue(id), isTrue);
      transport.accepting = true;
      await outbox.flush((q, p, k) async {
        await transport.enqueue(q, p, idempotencyKey: k);
        return true;
      });
      expect(controller.messages, isEmpty);
      await controller.poll();
      expect(controller.messages.single.text, 'hello');
      expect(controller.messages.single.relaySeq, isNull);
    });

    test('unknown transport error is not claimed permanent', () async {
      transport.throwUnknown = true;
      await expectLater(controller.send('hello'), throwsStateError);
      final id = controller.deadLetterIds.single;
      final failure = controller.deadLetterFailure(id);
      expect(failure?.code, 'UNKNOWN');
      expect(failure?.retryable, isNull);
      expect(failure?.permanent, isFalse);
    });

  });

  test('default policy: failed manual retry re-dead-letters, not stranded',
      () async {
    final transport = _FlakyTransport();
    final lines = <String>[];
    final outbox = DurableOutbox(
      (read: () => List.of(lines), append: (line) async => lines.add(line)),
    ); // default maxAttempts 5
    final identity = DeviceIdentity.generate();
    final controller = ChatController(
      transport: transport,
      identity: identity,
      peerPublicKeyB64: identity.publicKeyB64,
      myQueue: 'me',
      peerQueue: 'peer',
      outbox: outbox,
      idGenerator: () => 'env-default',
    );
    await expectLater(controller.send('hello'), throwsStateError);
    for (var i = 0; i < 4; i++) {
      await outbox.flush((q, p, k) async => false);
    }
    expect(controller.deadLetterIds, ['env-default']);
    expect(await controller.retryDeadLetter('env-default'), isFalse);
    // Back in dead letters (retryable again), never stranded pending.
    expect(controller.deadLetterIds, ['env-default']);
    expect(outbox.pending, isEmpty);
  });
}
