// Oversized-payload guard: a message whose sealed envelope would
// exceed the relay payload cap is refused by ChatController.send
// before anything is queued — never journaled, never dead-lettered
// for the relay to refuse permanently on every retry.
import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/chat/chat_controller.dart';
import 'package:majlis_app/features/chat/chat_screen.dart';
import 'package:majlis_app/features/chat/outbox.dart';
import 'package:majlis_app/features/chat/relay_transport.dart';
import 'package:majlis_app/features/chat/sealed_envelope.dart';
import 'package:majlis_app/l10n/generated/app_localizations.dart';

class _FailingTransport implements RelayTransport {
  bool failEnqueue = false;
  final LoopbackRelayTransport inner = LoopbackRelayTransport();

  @override
  Future<RelayMessage> enqueue(
    String queue,
    String payload, {
    String? idempotencyKey,
  }) {
    if (failEnqueue) {
      throw RelayTransportException(
        'NETWORK',
        'relay unreachable',
        retryable: true,
      );
    }
    return inner.enqueue(queue, payload, idempotencyKey: idempotencyKey);
  }

  @override
  Future<List<RelayMessage>> poll(String queue, {int maxBatch = 50}) =>
      inner.poll(queue, maxBatch: maxBatch);

  @override
  Future<void> ack(String queue, List<String> ids) => inner.ack(queue, ids);
}

void main() {
  ({ChatController controller, List<String> journal, _FailingTransport relay})
  build({int? maxEnvelopeBytes, DeviceIdentity? identity}) {
    final journal = <String>[];
    final relay = _FailingTransport();
    final me = identity ?? DeviceIdentity.generate();
    final peer = DeviceIdentity.generate();
    final controller = ChatController(
      transport: relay,
      identity: me,
      peerPublicKeyB64: peer.publicKeyB64,
      myQueue: 'me',
      peerQueue: 'peer',
      outbox: DurableOutbox((
        read: () => List.of(journal),
        append: (line) async => journal.add(line),
      )),
      maxEnvelopeBytes: maxEnvelopeBytes ?? relayMaxPayloadBytes,
    );
    return (controller: controller, journal: journal, relay: relay);
  }

  test('default cap: plaintext at the cap refused, nothing queued', () async {
    final (:controller, :journal, :relay) = build();
    await expectLater(
      controller.send('a' * relayMaxPayloadBytes),
      throwsA(
        isA<MessageTooLargeException>()
            .having((e) => e.limitBytes, 'limitBytes', relayMaxPayloadBytes)
            // Plaintext alone proved it: sealing was skipped, so
            // no exact envelope size is claimed.
            .having((e) => e.envelopeBytes, 'envelopeBytes', isNull),
      ),
    );
    expect(journal, isEmpty);
    expect(controller.outbox.pending, isEmpty);
    expect(controller.outbox.dead, isEmpty);
    expect(controller.deadLetterIds, isEmpty);
    expect(relay.inner.storedCount('peer'), 0);
    expect(controller.messages, isEmpty);
    expect(controller.hasSendFailure, isTrue);
    expect(controller.hasSendTooLargeFailure, isTrue);
  });

  test('boundary band: exact envelope size decides, at cap fits', () async {
    // Measure the exact envelope for a fixed text/id first: size is
    // deterministic (fixed-length fields), only content is random.
    final identity = DeviceIdentity.generate();
    final probe = build(identity: identity);
    final sent = await probe.controller.send('x' * 100);
    final exact = sent.envelopeBytes!;
    expect(exact, greaterThan(100));

    // One byte under the exact size: refused after sealing, with
    // the exact size reported, still nothing queued.
    final under = build(maxEnvelopeBytes: exact - 1, identity: identity);
    await expectLater(
      under.controller.send('x' * 100),
      throwsA(
        isA<MessageTooLargeException>()
            .having((e) => e.limitBytes, 'limitBytes', exact - 1)
            .having((e) => e.envelopeBytes, 'envelopeBytes', exact),
      ),
    );
    expect(under.journal, isEmpty);
    expect(under.controller.deadLetterIds, isEmpty);

    // Exactly at the cap: fits and is accepted.
    final atCap = build(maxEnvelopeBytes: exact, identity: identity);
    final accepted = await atCap.controller.send('x' * 100);
    expect(accepted.envelopeBytes, exact);
    expect(atCap.controller.hasSendFailure, isFalse);
  });

  test('Arabic text is measured in UTF-8 bytes, not characters', () async {
    // 300 Arabic chars = 300 code units but 600 UTF-8 bytes: over
    // a 512 cap by bytes alone, refused before sealing.
    final (:controller, :journal, relay: _) = build(maxEnvelopeBytes: 512);
    await expectLater(
      controller.send('س' * 300),
      throwsA(
        isA<MessageTooLargeException>().having(
          (e) => e.envelopeBytes,
          'envelopeBytes',
          isNull,
        ),
      ),
    );
    expect(journal, isEmpty);
    expect(controller.hasSendTooLargeFailure, isTrue);
  });

  test('success clears it; a generic failure supersedes it', () async {
    final (:controller, journal: _, :relay) = build(maxEnvelopeBytes: 512);
    await expectLater(
      controller.send('a' * 400),
      throwsA(isA<MessageTooLargeException>()),
    );
    expect(controller.hasSendTooLargeFailure, isTrue);

    await controller.send('short');
    expect(controller.hasSendFailure, isFalse);
    expect(controller.hasSendTooLargeFailure, isFalse);

    await expectLater(
      controller.send('a' * 400),
      throwsA(isA<MessageTooLargeException>()),
    );
    relay.failEnqueue = true;
    await expectLater(controller.send('short again'), throwsStateError);
    // The standing failure is now the generic one: the screen must
    // not keep saying "too large" about a short message.
    expect(controller.hasSendFailure, isTrue);
    expect(controller.hasSendTooLargeFailure, isFalse);
  });

  testWidgets('screen shows shorten-it notice and keeps the draft', (
    tester,
  ) async {
    final (:controller, journal: _, relay: _) = build(maxEnvelopeBytes: 512);
    await tester.pumpWidget(
      MaterialApp(
        locale: const Locale('ar'),
        supportedLocales: AppLocalizations.supportedLocales,
        localizationsDelegates: const [
          AppLocalizations.delegate,
          GlobalMaterialLocalizations.delegate,
          GlobalWidgetsLocalizations.delegate,
          GlobalCupertinoLocalizations.delegate,
        ],
        home: ChatScreen(controller: controller),
      ),
    );
    await tester.pumpAndSettle();

    final draft = 'a' * 400;
    await tester.enterText(find.byType(TextField), draft);
    await tester.tap(find.byTooltip('إرسال'));
    await tester.pumpAndSettle();

    expect(
      find.text('الرسالة كبيرة جدا على الإرسال. اختصرها وحاول مرة أخرى.'),
      findsOneWidget,
    );
    // Not the generic notice, no dead-letter banner, draft kept so
    // the user can shorten the very text that was refused.
    expect(find.text('تعذر الإرسال'), findsNothing);
    expect(controller.deadLetterIds, isEmpty);
    expect(find.widgetWithText(TextField, draft), findsOneWidget);
  });
}
