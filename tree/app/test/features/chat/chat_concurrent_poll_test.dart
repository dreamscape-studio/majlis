// Concurrent refresh/poll race: overlapping poll() calls must not
// fetch the same batch twice (double duplicate/failedToOpen counts,
// acking ids a pass never handled), a throwing pass must not wedge
// queued passes, and refresh taps during an in-flight refresh must
// coalesce into one trailing refresh instead of stacking polls whose
// completion order could resurrect a stale failure notice.
import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/chat/chat_controller.dart';
import 'package:majlis_app/features/chat/chat_screen.dart';
import 'package:majlis_app/features/chat/outbox.dart';
import 'package:majlis_app/features/chat/relay_transport.dart';
import 'package:majlis_app/features/chat/sealed_envelope.dart';
import 'package:majlis_app/l10n/generated/app_localizations.dart';

/// Transport whose poll blocks on [gate] (when set) and then returns
/// [batch] verbatim every time, like a relay redelivering unacked
/// messages. Records poll/ack calls so double-handling is visible.
class _GatedTransport implements RelayTransport {
  Completer<void>? gate;
  Completer<void>? enqueueGate;
  List<RelayMessage> batch = const [];
  bool pollFails = false;
  bool enqueueFails = false;
  int pollCalls = 0;
  final List<List<String>> ackCalls = [];

  @override
  Future<RelayMessage> enqueue(
    String queue,
    String payload, {
    String? idempotencyKey,
  }) async {
    final gate = enqueueGate;
    if (gate != null) await gate.future;
    if (enqueueFails) {
      throw RelayTransportException('NETWORK', 'down', retryable: true);
    }
    return RelayMessage(
      id: 'relay-$idempotencyKey',
      queue: queue,
      payload: payload,
      seq: 1,
      enqueuedAtMs: 0,
      deliveries: 1,
    );
  }

  @override
  Future<List<RelayMessage>> poll(String queue, {int maxBatch = 50}) async {
    pollCalls++;
    // Capture the failure verdict at entry: a relay that recovers
    // while this call is gated must not retroactively fix it.
    final fails = pollFails;
    final gate = this.gate;
    if (gate != null) await gate.future;
    if (fails) {
      throw RelayTransportException('NETWORK', 'down', retryable: true);
    }
    return batch;
  }

  @override
  Future<void> ack(String queue, List<String> ids) async {
    ackCalls.add(List.of(ids));
  }
}

ChatController _controller(_GatedTransport transport, DeviceIdentity id) =>
    ChatController(
      transport: transport,
      identity: id,
      peerPublicKeyB64: id.publicKeyB64,
      myQueue: 'me',
      peerQueue: 'me',
    );

RelayMessage _stored(String id, String payload, int seq) => RelayMessage(
  id: id,
  queue: 'me',
  payload: payload,
  seq: seq,
  enqueuedAtMs: 0,
  deliveries: 1,
);

void main() {
  group('ChatController concurrent poll', () {
    test(
      'overlapping polls serialize; journal opens once under redelivery',
      () async {
        final transport = _GatedTransport();
        final identity = DeviceIdentity.generate();
        final controller = _controller(transport, identity);
        // One valid envelope (sealed to self) + one poison payload.
        final envelope = sealAuthenticatedMessage(
          sender: identity,
          recipientPublicKeyB64: identity.publicKeyB64,
          messageId: 'env-1',
          plaintext: 'hello',
        );
        transport.batch = [
          _stored('r1', envelope.serialize(), 1),
          _stored('r2', 'not-an-envelope', 2),
        ];
        transport.gate = Completer<void>();

        final first = controller.poll();
        final second = controller.poll();
        // Let both calls reach the transport if they were going to:
        // serialized, only the first pass may be inside poll().
        await Future<void>.delayed(Duration.zero);
        expect(transport.pollCalls, 1);

        transport.gate!.complete();
        final firstOpened = await first;
        final secondOpened = await second;

        expect(firstOpened.map((m) => m.id), ['env-1']);
        // Second pass re-fetches the (still unacked-looking) batch
        // from this fake, but the replay journal drops the valid
        // envelope as a duplicate exactly once — it is not opened
        // twice, and the poison payload is counted once per pass
        // that actually fetched it, never twice for one fetch.
        expect(secondOpened, isEmpty);
        expect(controller.messages.map((m) => m.id), ['env-1']);
        expect(controller.duplicatesDropped, 1);
        expect(controller.failedToOpen, 2);
        expect(transport.pollCalls, 2);
        expect(transport.ackCalls, [
          ['r1', 'r2'],
          ['r1', 'r2'],
        ]);
      },
    );

    test('a throwing pass reaches only its caller; queued pass runs', () async {
      final transport = _GatedTransport()..pollFails = true;
      final controller = _controller(transport, DeviceIdentity.generate());
      transport.gate = Completer<void>();

      final first = controller.poll();
      final second = controller.poll();
      await Future<void>.delayed(Duration.zero);
      expect(transport.pollCalls, 1);

      // Relay recovers before the queued pass starts.
      transport.pollFails = false;
      transport.gate!.complete();

      await expectLater(first, throwsA(isA<RelayTransportException>()));
      expect(await second, isEmpty);
      expect(transport.pollCalls, 2);
    });
  });

  group('ChatScreen concurrent refresh', () {
    Future<void> pumpScreen(
      WidgetTester tester,
      ChatController controller,
    ) async {
      await tester.pumpWidget(
        MaterialApp(
          locale: const Locale('en'),
          localizationsDelegates: const [
            AppLocalizations.delegate,
            GlobalMaterialLocalizations.delegate,
            GlobalWidgetsLocalizations.delegate,
            GlobalCupertinoLocalizations.delegate,
          ],
          supportedLocales: AppLocalizations.supportedLocales,
          home: ChatScreen(controller: controller),
        ),
      );
      await tester.pump();
    }

    testWidgets(
      'refresh taps during in-flight refresh coalesce to one trailing '
      'poll; stale failure never overwrites fresher success',
      (tester) async {
        final transport = _GatedTransport()..pollFails = true;
        final controller = _controller(transport, DeviceIdentity.generate());
        transport.gate = Completer<void>();

        await pumpScreen(tester, controller);
        // initState refresh is in flight, blocked on the gate.
        expect(transport.pollCalls, 1);

        // Two taps while in flight: no stacked polls.
        await tester.tap(find.byIcon(Icons.refresh));
        await tester.tap(find.byIcon(Icons.refresh));
        await tester.pump();
        expect(transport.pollCalls, 1);

        // Relay recovers; release the in-flight (failing) poll. The
        // coalesced trailing refresh then succeeds, so the failure
        // notice from the older poll must not remain.
        transport.pollFails = false;
        transport.gate!.complete();
        await tester.pump();
        await tester.pump();
        await tester.pump();

        expect(transport.pollCalls, 2);
        expect(find.text('Could not refresh. Try again.'), findsNothing);
      },
    );

    testWidgets('failed refresh shows notice; next success clears it', (
      tester,
    ) async {
      final transport = _GatedTransport()..pollFails = true;
      final controller = _controller(transport, DeviceIdentity.generate());

      await pumpScreen(tester, controller);
      await tester.pump();
      expect(find.text('Could not refresh. Try again.'), findsOneWidget);

      transport.pollFails = false;
      await tester.tap(find.byIcon(Icons.refresh));
      await tester.pump();
      await tester.pump();
      expect(find.text('Could not refresh. Try again.'), findsNothing);
      expect(transport.pollCalls, 2);
    });

    testWidgets('refresh completing during a failed retry keeps its notice: '
        'retry must not write back a stale snapshot', (tester) async {
      final transport = _GatedTransport()
        ..enqueueFails = true
        ..pollFails = true;
      final lines = <String>[];
      final identity = DeviceIdentity.generate();
      final controller = ChatController(
        transport: transport,
        identity: identity,
        peerPublicKeyB64: identity.publicKeyB64,
        myQueue: 'me',
        peerQueue: 'peer',
        outbox: DurableOutbox((
          read: () => List.of(lines),
          append: (line) async => lines.add(line),
        ), maxAttempts: 1),
        idGenerator: () => 'env-race-1',
      );
      await expectLater(controller.send('msg'), throwsStateError);
      expect(controller.deadLetterIds, ['env-race-1']);

      transport.gate = Completer<void>();
      await pumpScreen(tester, controller);
      // initState refresh in flight (will fail); banner is up.
      expect(transport.pollCalls, 1);
      expect(find.text('Retry'), findsOneWidget);

      // Start the retry; its flush blocks on the enqueue gate.
      transport.enqueueGate = Completer<void>();
      await tester.tap(find.text('Retry'));
      await tester.pump();

      // Refresh completes during the retry and raises the notice.
      transport.gate!.complete();
      await tester.pump();
      await tester.pump();
      expect(find.text('Could not refresh. Try again.'), findsOneWidget);

      // Retry is refused; it never polled, so it must not clear
      // the fresher refresh notice with its start-of-retry state.
      transport.enqueueGate!.complete();
      await tester.pump();
      await tester.pump();
      await tester.pump();
      expect(find.text('Could not refresh. Try again.'), findsOneWidget);
    });
  });
}
