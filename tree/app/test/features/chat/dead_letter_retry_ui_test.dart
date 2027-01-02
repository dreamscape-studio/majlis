// Dead-letter retry UI: banner with localized count + per-envelope
// retry button; failed retry stays visible with localized failure
// text, successful retry clears the banner. Arabic RTL surface.
// Also: count>1 plural categories, multi-id busy state (all actions
// disabled while one retry is in flight), liveRegion semantics,
// numbered-action renumbering after a failed/successful retry, and
// dispose mid-refresh / mid-retry / mid-send (late completions must
// not touch the dead State), dispose with the discard dialog
// open (a confirmed discard still lands; cancel leaves the letter;
// a journal-failed discard after dispose surfaces on the next
// screen), a send failing after dispose surfacing on the next
// screen (controller-held send failure, cleared by later success),
// and a retry failing after dispose surfacing on the next screen
// (controller-held per-letter retry failure aggregate), a refresh
// failing after dispose surfacing on the next screen
// (controller-held refresh failure), and a completed refresh
// re-deriving every held notice so a recovery that landed while
// the screen was mounted cannot leave a stale notice up, a
// recovery/failure landing after a remount during its flight
// settling the new screen's notices live (controller notice
// listeners), a controller swap re-seeding the notices and
// dropping the old flight's busy/snapshot state (its late
// outcome must not touch the new conversation or a newer
// flight, and a swapped-away send must not eat the new draft), a
// swap away and back restoring a still-running flight (busy,
// snapshot, focus, per-conversation compose drafts) while a
// settled flight and its sent text never resurrect, a
// failure landing while another conversation is shown surfacing
// on swap back, an RTL/mixed-direction compose draft restoring
// its backwards selection and affinity verbatim while its IME
// composing region commits at swap-away (never resurrects), an
// identical draft deleted and retyped during a send surviving
// its accepted landing (draft revision, not text, is identity),
// local-only no-op retry/discard notices surviving
// the round-trip (including landing while swapped away) without
// leaking, banner focus landing on Refresh at a swap, the
// frozen retry snapshot re-rendering its captured failure when
// locale or Simple/Pro mode switches mid-flight (including a
// null failure after a restart, which must stay generic and
// invent no code, and a Pro refusal code with its HTTP status,
// including when the locale/Pro switch happens across a
// controller swap away and back mid-flight),
// narrow-width /
// large-text layout (no row or column overflow, compose stays
// on-screen, Retry stays tappable), software-keyboard inset
// layout (compose above the keyboard, list minimum kept,
// Retry scroll-reachable at 2x Arabic Pro), dead-letter actions
// stacking full-width under the label at large text instead of
// squeezing side by side (including Arabic RTL, where the stack
// must keep Retry above Discard with both edges aligned, and
// the busy state, where the retrying row's stacked action reads
// Waiting, stays full-width above its Discard, and every
// stacked action is disabled until the flight settles, and
// keyboard focus on a Retry surviving the text scale crossing
// the 1.5x stacking threshold in both directions on the same
// envelope's keyed focus node, and the same crossing for a
// Discard, whose surviving focus must open the confirmation
// dialog for that same envelope and never another letter), and
// collapsed-header semantics at a very small height (a 48dp
// header floor keeps the banner scroll-reachable and its
// numbered actions operable through assistive tech instead of
// collapsing to a hidden zero-height viewport), and
// keyboard focus restoration: busy disabling the focused Retry
// must not lose focus or leave it positional on a different
// envelope after renumbering, and the Discard confirmation
// dialog opens on Cancel (never the destructive action), returns
// focus to the same envelope's Discard on cancel, and lands on a
// safe operable target (first remaining Retry, else Refresh)
// after a confirmed discard removes the row.
import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/chat/chat_controller.dart';
import 'package:majlis_app/features/chat/chat_screen.dart';
import 'package:majlis_app/features/chat/outbox.dart';
import 'package:majlis_app/features/chat/relay_transport.dart';
import 'package:majlis_app/features/chat/sealed_envelope.dart';
import 'package:majlis_app/l10n/generated/app_localizations.dart';

class _FlakyTransport implements RelayTransport {
  bool accepting = false;
  bool permanent = false;
  bool pollFails = false;

  /// HTTP status carried by the refusal, when the test wants the
  /// Pro label's status suffix exercised.
  int? statusCode;

  /// When set, enqueue blocks until the test completes it, so the
  /// in-flight (busy) UI state can be asserted deterministically.
  Completer<void>? gate;
  int enqueueCalls = 0;

  /// Idempotency keys in enqueue order, so a test can prove which
  /// envelope a numbered banner action actually acted on.
  final enqueueKeys = <String?>[];

  /// When set, poll blocks until the test completes it, so the
  /// screen can be disposed mid-refresh deterministically.
  Completer<void>? pollGate;
  int pollCalls = 0;

  @override
  Future<RelayMessage> enqueue(
    String queue,
    String payload, {
    String? idempotencyKey,
  }) async {
    enqueueCalls++;
    enqueueKeys.add(idempotencyKey);
    final gate = this.gate;
    if (gate != null) await gate.future;
    if (!accepting) {
      throw RelayTransportException(
        permanent ? 'PAYLOAD_TOO_LARGE' : 'NETWORK',
        'down',
        status: statusCode,
        retryable: !permanent,
      );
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
    final pollGate = this.pollGate;
    if (pollGate != null) await pollGate.future;
    if (pollFails) {
      throw RelayTransportException('NETWORK', 'down', retryable: true);
    }
    return const [];
  }

  @override
  Future<void> ack(String queue, List<String> ids) async {}
}

/// Controller whose retry outcome can be held in flight, so a
/// test can land it after a controller swap. The gate sits
/// before the real retry, so completing it after the letter
/// resolved elsewhere produces a genuine no-op outcome (the
/// production retry records nothing for a non-dead id) whose
/// landing the screen must still settle on its own
/// conversation — the screen must not assume a no-op retry
/// settles synchronously on the bound conversation.
class _GatedRetryController extends ChatController {
  _GatedRetryController({
    required super.transport,
    required super.identity,
    required super.peerPublicKeyB64,
    required super.myQueue,
    required super.peerQueue,
    super.outbox,
    super.idGenerator,
  });

  Completer<void>? retryGate;

  @override
  Future<bool> retryDeadLetter(String envelopeId) async {
    final gate = retryGate;
    if (gate != null) await gate.future;
    return super.retryDeadLetter(envelopeId);
  }
}

/// Controller whose outbox already holds [count] dead letters
/// (relay down, one attempt each), ids `env-ui-1`..`env-ui-N`.
Future<ChatController> _withDeadLetters(
  _FlakyTransport transport,
  int count, {
  bool gatedRetry = false,
}) async {
  final lines = <String>[];
  final identity = DeviceIdentity.generate();
  var next = 0;
  final outbox = DurableOutbox((
    read: () => List.of(lines),
    append: (line) async => lines.add(line),
  ), maxAttempts: 1);
  String nextId() => 'env-ui-${++next}';
  final controller = gatedRetry
      ? _GatedRetryController(
          transport: transport,
          identity: identity,
          peerPublicKeyB64: identity.publicKeyB64,
          myQueue: 'me',
          peerQueue: 'peer',
          outbox: outbox,
          idGenerator: nextId,
        )
      : ChatController(
          transport: transport,
          identity: identity,
          peerPublicKeyB64: identity.publicKeyB64,
          myQueue: 'me',
          peerQueue: 'peer',
          outbox: outbox,
          idGenerator: nextId,
        );
  for (var i = 0; i < count; i++) {
    await expectLater(controller.send('msg $i'), throwsStateError);
  }
  expect(controller.deadLetterIds, hasLength(count));
  return controller;
}

Future<void> _pumpChat(
  WidgetTester tester,
  ChatController controller, {
  Locale locale = const Locale('en'),
  bool proMode = false,

  /// Narrow-width layout checks: logical surface size and text
  /// scale. Null keeps the default test surface / 1x text.
  Size? size,
  double textScale = 1.0,

  /// Software-keyboard height (viewInsets bottom) already open
  /// when the screen pumps. Zero keeps the keyboard closed; a
  /// test can also open it after pumping via tester.view.
  double keyboardInset = 0,

  /// Bottom safe-area inset (gesture/nav bar, viewPadding
  /// bottom) already present when the screen pumps.
  double bottomInset = 0,

  /// False when a gated poll/send would make pumpAndSettle hang;
  /// the caller pumps manually instead.
  bool settle = true,
}) async {
  if (size != null) {
    tester.view.physicalSize = size;
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);
  }
  if (keyboardInset > 0) {
    tester.view.viewInsets = FakeViewPadding(bottom: keyboardInset);
    addTearDown(tester.view.reset);
  }
  if (bottomInset > 0) {
    tester.view.padding = FakeViewPadding(bottom: bottomInset);
    addTearDown(tester.view.reset);
  }
  await tester.pumpWidget(
    MaterialApp(
      locale: locale,
      supportedLocales: AppLocalizations.supportedLocales,
      localizationsDelegates: const [
        AppLocalizations.delegate,
        GlobalMaterialLocalizations.delegate,
        GlobalWidgetsLocalizations.delegate,
        GlobalCupertinoLocalizations.delegate,
      ],
      theme: ThemeData(brightness: Brightness.dark, useMaterial3: true),
      builder: (context, child) => MediaQuery(
        data: MediaQuery.of(context)
            .copyWith(textScaler: TextScaler.linear(textScale)),
        child: child!,
      ),
      home: ChatScreen(controller: controller, proMode: proMode),
    ),
  );
  if (settle) await tester.pumpAndSettle();
}

void main() {
  testWidgets('dead-letter banner retries, failure stays, success clears', (
    tester,
  ) async {
    final transport = _FlakyTransport();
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
      idGenerator: () => 'env-ui-1',
    );
    await expectLater(controller.send('hello'), throwsStateError);
    expect(controller.deadLetterIds, ['env-ui-1']);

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
        theme: ThemeData(brightness: Brightness.dark, useMaterial3: true),
        home: ChatScreen(controller: controller),
      ),
    );
    await tester.pumpAndSettle();

    expect(find.text('رسالة واحدة تعذر إرسالها'), findsOneWidget);
    expect(find.text('env-ui-1'), findsNothing); // id hidden in Simple
    expect(find.textContaining('NETWORK'), findsNothing); // reason too
    expect(find.widgetWithText(TextButton, 'إعادة المحاولة'), findsOneWidget);

    // Relay still down: banner stays, localized failure announced.
    await tester.tap(find.widgetWithText(TextButton, 'إعادة المحاولة'));
    await tester.pumpAndSettle();
    expect(find.text('ما زال تعذر الإرسال'), findsOneWidget);
    expect(controller.deadLetterIds, ['env-ui-1']);

    // Relay back: retry succeeds and the banner clears.
    transport.accepting = true;
    await tester.tap(find.widgetWithText(TextButton, 'إعادة المحاولة'));
    await tester.pumpAndSettle();
    expect(find.text('رسالة واحدة تعذر إرسالها'), findsNothing);
    expect(find.widgetWithText(TextButton, 'إعادة المحاولة'), findsNothing);
    expect(controller.deadLetterIds, isEmpty);
    // Peer-mode bubble finalized on acceptance, visible in the list.
    expect(find.text('hello'), findsOneWidget);
  });

  testWidgets('Pro banner shows envelope id and refusal code', (tester) async {
    final transport = _FlakyTransport();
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
      idGenerator: () => 'env-ui-pro',
    );
    await expectLater(controller.send('hello'), throwsStateError);

    await tester.pumpWidget(
      MaterialApp(
        locale: const Locale('en'),
        supportedLocales: AppLocalizations.supportedLocales,
        localizationsDelegates: const [
          AppLocalizations.delegate,
          GlobalMaterialLocalizations.delegate,
          GlobalWidgetsLocalizations.delegate,
          GlobalCupertinoLocalizations.delegate,
        ],
        theme: ThemeData(brightness: Brightness.dark, useMaterial3: true),
        home: ChatScreen(controller: controller, proMode: true),
      ),
    );
    await tester.pumpAndSettle();

    expect(find.text('env-ui-pro · NETWORK'), findsOneWidget);
  });
  testWidgets('permanent failure explains itself; discard needs confirm', (
    tester,
  ) async {
    final transport = _FlakyTransport()..permanent = true;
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
      idGenerator: () => 'env-ui-perm',
    );
    await expectLater(controller.send('hello'), throwsStateError);

    await tester.pumpWidget(
      MaterialApp(
        locale: const Locale('en'),
        supportedLocales: AppLocalizations.supportedLocales,
        localizationsDelegates: const [
          AppLocalizations.delegate,
          GlobalMaterialLocalizations.delegate,
          GlobalWidgetsLocalizations.delegate,
          GlobalCupertinoLocalizations.delegate,
        ],
        theme: ThemeData(brightness: Brightness.dark, useMaterial3: true),
        home: ChatScreen(controller: controller),
      ),
    );
    await tester.pumpAndSettle();

    // Simple mode: localized permanent explanation, not generic text,
    // and no envelope id / refusal code leaked.
    expect(find.textContaining('cannot be sent as it is'), findsOneWidget);
    expect(find.textContaining('env-ui-perm'), findsNothing);
    expect(find.textContaining('PAYLOAD_TOO_LARGE'), findsNothing);

    // Discard asks first; Cancel keeps the dead letter.
    await tester.tap(find.text('Discard'));
    await tester.pumpAndSettle();
    expect(
      find.textContaining('Discard this message permanently?'),
      findsOneWidget,
    );
    await tester.tap(find.text('Cancel'));
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-perm']);

    // Confirming discards for good: banner clears, no fake bubble.
    await tester.tap(find.text('Discard'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Discard').last);
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, isEmpty);
    expect(controller.messages, isEmpty);
    expect(find.textContaining('cannot be sent as it is'), findsNothing);
  });
  testWidgets('discard journal failure keeps banner, shows failure', (
    tester,
  ) async {
    final transport = _FlakyTransport()..permanent = true;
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
        append: (line) async {
          if (line.contains('"abandon"')) throw StateError('disk full');
          lines.add(line);
        },
      ), maxAttempts: 1),
      idGenerator: () => 'env-ui-diskfull',
    );
    await expectLater(controller.send('hello'), throwsStateError);

    await tester.pumpWidget(
      MaterialApp(
        locale: const Locale('en'),
        supportedLocales: AppLocalizations.supportedLocales,
        localizationsDelegates: const [
          AppLocalizations.delegate,
          GlobalMaterialLocalizations.delegate,
          GlobalWidgetsLocalizations.delegate,
          GlobalCupertinoLocalizations.delegate,
        ],
        theme: ThemeData(brightness: Brightness.dark, useMaterial3: true),
        home: ChatScreen(controller: controller),
      ),
    );
    await tester.pumpAndSettle();
    await tester.tap(find.text('Discard'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Discard').last);
    await tester.pumpAndSettle();

    // Entry stays dead (never lost), failure surfaced, no crash.
    expect(controller.deadLetterIds, ['env-ui-diskfull']);
    expect(find.text('Could not discard. Try again.'), findsOneWidget);
    // The failure is announced, not just shown.
    final semantics = tester.ensureSemantics();
    expect(
      tester.getSemantics(find.text('Could not discard. Try again.')),
      matchesSemantics(
        label: 'Could not discard. Try again.',
        isLiveRegion: true,
      ),
    );
    semantics.dispose();
    expect(tester.takeException(), isNull);
  });

  testWidgets('journal failure on retry shows failure with banner gone', (
    tester,
  ) async {
    // Sole dead letter; the store starts failing on the retry's
    // attempt journal append, after the requeue append succeeded.
    // The envelope ends pending — not dead, so the banner is gone —
    // and the retry failure must still be shown and announced
    // instead of vanishing with the banner.
    final transport = _FlakyTransport();
    final lines = <String>[];
    var failAttemptAppend = false;
    var nextId = 0;
    final identity = DeviceIdentity.generate();
    final controller = ChatController(
      transport: transport,
      identity: identity,
      peerPublicKeyB64: identity.publicKeyB64,
      myQueue: 'me',
      peerQueue: 'peer',
      outbox: DurableOutbox((
        read: () => List.of(lines),
        append: (line) async {
          if (failAttemptAppend && line.contains('"attempt"')) {
            throw StateError('disk full');
          }
          lines.add(line);
        },
      ), maxAttempts: 1),
      idGenerator: () => 'env-ui-journal-${++nextId}',
    );
    await expectLater(controller.send('hello'), throwsStateError);
    expect(controller.deadLetterIds, ['env-ui-journal-1']);
    await _pumpChat(tester, controller);
    expect(find.text('1 message could not be sent'), findsOneWidget);

    failAttemptAppend = true;
    await tester.tap(find.widgetWithText(TextButton, 'Retry'));
    await tester.pumpAndSettle();

    expect(controller.deadLetterIds, isEmpty);
    expect(controller.outbox.pending.keys, ['env-ui-journal-1']);
    expect(find.text('1 message could not be sent'), findsNothing);
    expect(find.widgetWithText(TextButton, 'Retry'), findsNothing);
    expect(find.text('Still could not send'), findsOneWidget);
    final semantics = tester.ensureSemantics();
    expect(
      tester.getSemantics(find.text('Still could not send')),
      matchesSemantics(label: 'Still could not send', isLiveRegion: true),
    );
    semantics.dispose();
    expect(tester.takeException(), isNull);

    // Store recovers and the relay accepts: sending a new message
    // flushes the stranded pending envelope too, the stale retry
    // failure clears, and both bubbles are real.
    failAttemptAppend = false;
    transport.accepting = true;
    await tester.enterText(find.byType(TextField), 'again');
    await tester.tap(find.byIcon(Icons.send));
    await tester.pumpAndSettle();
    expect(find.text('Still could not send'), findsNothing);
    expect(controller.outbox.pending, isEmpty);
    expect(find.text('hello'), findsOneWidget);
    expect(find.text('again'), findsOneWidget);
  });

  testWidgets('banner count uses plural categories above one', (tester) async {
    // Arabic exercises two/few/many, Russian few/many/one, English
    // other. Expected strings are the ARB plural forms verbatim, so
    // a category regression (e.g. always "other") fails here.
    const cases = <(Locale, int, String)>[
      (Locale('ar'), 2, 'رسالتان تعذر إرسالهما'),
      (Locale('ar'), 5, '5 رسائل تعذر إرسالها'),
      (Locale('ar'), 11, '11 رسالة تعذر إرسالها'),
      (Locale('ru'), 2, '2 сообщения не удалось отправить'),
      (Locale('ru'), 5, '5 сообщений не удалось отправить'),
      (Locale('ru'), 21, '21 сообщение не удалось отправить'),
      (Locale('en'), 2, '2 messages could not be sent'),
    ];
    for (final (locale, count, expected) in cases) {
      final controller = await _withDeadLetters(_FlakyTransport(), count);
      await _pumpChat(tester, controller, locale: locale);
      expect(
        find.text(expected),
        findsOneWidget,
        reason: '${locale.languageCode} count=$count',
      );
    }
  });

  testWidgets('one retry in flight disables every other action', (
    tester,
  ) async {
    // Permanent refusals: Simple rows carry the permanent
    // explanation, which must not flip to generic text mid-retry
    // (the retrying envelope is pending, so its live failure
    // lookup returns null; labels are frozen with the banner).
    final transport = _FlakyTransport()..permanent = true;
    final controller = await _withDeadLetters(transport, 3);
    await _pumpChat(tester, controller);
    expect(find.text('3 messages could not be sent'), findsOneWidget);
    expect(find.textContaining('cannot be sent as it is'), findsNWidgets(3));
    expect(find.widgetWithText(TextButton, 'Retry'), findsNWidgets(3));
    expect(find.widgetWithText(TextButton, 'Discard'), findsNWidgets(3));

    // Relay accepts, but slowly: the retry stays in flight.
    final callsBefore = transport.enqueueCalls;
    transport
      ..accepting = true
      ..gate = Completer<void>();
    await tester.tap(find.widgetWithText(TextButton, 'Retry').first);
    await tester.pump();

    // Only the retrying row says Waiting; every banner button
    // (other retries + all discards) and the refresh/send actions
    // are disabled while busy.
    expect(find.widgetWithText(TextButton, 'Waiting'), findsOneWidget);
    expect(find.widgetWithText(TextButton, 'Retry'), findsNWidgets(2));
    for (final button in tester.widgetList<TextButton>(
      find.byType(TextButton),
    )) {
      expect(button.onPressed, isNull);
    }
    for (final button in tester.widgetList<IconButton>(
      find.byType(IconButton),
    )) {
      expect(button.onPressed, isNull);
    }
    // The retrying envelope is pending in the controller, but the
    // banner still counts and shows all three until the relay
    // answers — the count must not shrink on hope.
    expect(controller.deadLetterIds, ['env-ui-2', 'env-ui-3']);
    expect(find.text('3 messages could not be sent'), findsOneWidget);
    expect(find.textContaining('cannot be sent as it is'), findsNWidgets(3));
    // Disabled state is in semantics too, not only visual.
    final semantics = tester.ensureSemantics();
    expect(
      tester.getSemantics(find.bySemanticsLabel('Retry 2')),
      matchesSemantics(
        label: 'Retry 2',
        isButton: true,
        hasEnabledState: true,
        isEnabled: false,
        hasTapAction: false,
      ),
    );
    semantics.dispose();

    // Tapping a disabled retry starts nothing: still one attempt.
    await tester.tap(find.widgetWithText(TextButton, 'Retry').first);
    await tester.pump();
    expect(transport.enqueueCalls, callsBefore + 1);

    // Relay answers: retried envelope accepted, the other two stay
    // dead, count re-pluralizes, actions re-enable.
    transport.gate!.complete();
    transport.gate = null;
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-2', 'env-ui-3']);
    expect(find.text('2 messages could not be sent'), findsOneWidget);
    expect(find.widgetWithText(TextButton, 'Waiting'), findsNothing);
    for (final button in tester.widgetList<TextButton>(
      find.byType(TextButton),
    )) {
      expect(button.onPressed, isNotNull);
    }
  });

  testWidgets('count and retry failure are live regions', (tester) async {
    final semantics = tester.ensureSemantics();
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 2);
    await _pumpChat(tester, controller);

    // Count is announced to assistive tech, and each row's actions
    // carry distinct numbered button labels.
    expect(
      tester.getSemantics(find.text('2 messages could not be sent')),
      matchesSemantics(
        label: '2 messages could not be sent',
        isLiveRegion: true,
      ),
    );
    for (final label in ['Retry 1', 'Retry 2', 'Discard 1', 'Discard 2']) {
      expect(
        tester.getSemantics(find.bySemanticsLabel(label)),
        matchesSemantics(
          label: label,
          isButton: true,
          hasEnabledState: true,
          isEnabled: true,
          hasTapAction: true,
        ),
        reason: label,
      );
    }

    // Failed retry: the failure text appears as a live region too,
    // and the count stays announced with both letters still dead.
    await tester.tap(find.widgetWithText(TextButton, 'Retry').first);
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, hasLength(2));
    expect(
      tester.getSemantics(find.text('Still could not send')),
      matchesSemantics(label: 'Still could not send', isLiveRegion: true),
    );
    expect(
      tester.getSemantics(find.text('2 messages could not be sent')),
      matchesSemantics(
        label: '2 messages could not be sent',
        isLiveRegion: true,
      ),
    );
    semantics.dispose();
  });

  testWidgets('refresh failure is announced, success clears it', (
    tester,
  ) async {
    final semantics = tester.ensureSemantics();
    final transport = _FlakyTransport()..pollFails = true;
    final controller = await _withDeadLetters(transport, 0);
    await _pumpChat(tester, controller);

    // Initial poll failed: notice visible as a live region, no
    // uncaught async error, stale list never presented as current.
    expect(find.text('Could not refresh. Try again.'), findsOneWidget);
    expect(
      tester.getSemantics(find.text('Could not refresh. Try again.')),
      matchesSemantics(
        label: 'Could not refresh. Try again.',
        isLiveRegion: true,
      ),
    );

    // Relay back: tapping refresh clears the notice.
    transport.pollFails = false;
    await tester.tap(find.byIcon(Icons.refresh));
    await tester.pumpAndSettle();
    expect(find.text('Could not refresh. Try again.'), findsNothing);

    // And a later failure brings it back (not a one-shot).
    transport.pollFails = true;
    await tester.tap(find.byIcon(Icons.refresh));
    await tester.pumpAndSettle();
    expect(find.text('Could not refresh. Try again.'), findsOneWidget);
    semantics.dispose();
  });

  testWidgets('dead-letter actions are keyboard operable', (tester) async {
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 1);
    await _pumpChat(tester, controller);
    final callsBefore = transport.enqueueCalls;

    // Tab to Retry specifically, Enter activates it: a retry
    // attempt reaches the transport.
    Future<bool> tabToButton(String text) async {
      for (var i = 0; i < 16; i++) {
        await tester.sendKeyEvent(LogicalKeyboardKey.tab);
        await tester.pump();
        final ctx = FocusManager.instance.primaryFocus?.context;
        final button = ctx?.findAncestorWidgetOfExactType<TextButton>();
        final label = button?.child;
        if (label is Text && label.data == text) return true;
      }
      return false;
    }

    expect(
      await tabToButton('Retry'),
      isTrue,
      reason: 'Retry not tab-focusable',
    );
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(transport.enqueueCalls, greaterThan(callsBefore));

    // Tab on to Discard specifically, Enter opens the confirm
    // dialog; Cancel leaves the dead letter untouched.
    expect(
      await tabToButton('Discard'),
      isTrue,
      reason: 'Discard not tab-focusable',
    );
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(find.byType(AlertDialog), findsOneWidget);
    await tester.tap(find.widgetWithText(TextButton, 'Cancel'));
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, hasLength(1));
  });

  testWidgets('dead-letter actions: Space activates, focus ring visible',
      (tester) async {
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 1);
    await _pumpChat(tester, controller);
    final callsBefore = transport.enqueueCalls;

    Future<TextButton?> tabToButton(String text) async {
      for (var i = 0; i < 16; i++) {
        await tester.sendKeyEvent(LogicalKeyboardKey.tab);
        await tester.pump();
        final ctx = FocusManager.instance.primaryFocus?.context;
        final button = ctx?.findAncestorWidgetOfExactType<TextButton>();
        final label = button?.child;
        if (label is Text && label.data == text) return button;
      }
      return null;
    }

    // Focused Retry carries the gold ring; unfocused does not.
    final retry = await tabToButton('Retry');
    expect(retry, isNotNull, reason: 'Retry not tab-focusable');
    final focusedSide =
        retry!.style!.side!.resolve({WidgetState.focused});
    final unfocusedSide = retry.style!.side!.resolve(<WidgetState>{});
    expect(focusedSide!.color, const Color(0xFFD4AF37));
    expect(focusedSide.width, 2);
    expect(unfocusedSide!.color, Colors.transparent);
    expect(unfocusedSide.width, focusedSide.width,
        reason: 'focus must not shift layout');
    expect(
      retry.style!.overlayColor!.resolve({WidgetState.focused}),
      const Color(0xFFD4AF37).withValues(alpha: 0.18),
    );

    // Space (not only Enter) activates the focused Retry.
    await tester.sendKeyEvent(LogicalKeyboardKey.space);
    await tester.pumpAndSettle();
    expect(transport.enqueueCalls, greaterThan(callsBefore));

    // Space on focused Discard opens the confirm dialog.
    final discard = await tabToButton('Discard');
    expect(discard, isNotNull, reason: 'Discard not tab-focusable');
    expect(
      discard!.style!.side!.resolve({WidgetState.focused})!.color,
      const Color(0xFFD4AF37),
      reason: 'Discard carries the same focus ring as Retry',
    );
    await tester.sendKeyEvent(LogicalKeyboardKey.space);
    await tester.pumpAndSettle();
    expect(find.byType(AlertDialog), findsOneWidget);
    // The confirm dialog's own buttons carry the ring too: the
    // destructive step must not have the weakest focus indicator.
    final dialogButtons = tester
        .widgetList<TextButton>(find.descendant(
          of: find.byType(AlertDialog),
          matching: find.byType(TextButton),
        ))
        .toList();
    expect(dialogButtons, hasLength(2));
    for (final b in dialogButtons) {
      expect(
        b.style!.side!.resolve({WidgetState.focused})!.color,
        const Color(0xFFD4AF37),
      );
    }
    await tester.tap(find.widgetWithText(TextButton, 'Cancel'));
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, hasLength(1));
  });

  testWidgets('focus restored to same envelope Retry after failed retry',
      (tester) async {
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 3);
    await _pumpChat(tester, controller);

    Future<bool> tabToFirstRetry() async {
      for (var i = 0; i < 16; i++) {
        await tester.sendKeyEvent(LogicalKeyboardKey.tab);
        await tester.pump();
        final ctx = FocusManager.instance.primaryFocus?.context;
        final button = ctx?.findAncestorWidgetOfExactType<TextButton>();
        final label = button?.child;
        if (label is Text && label.data == 'Retry') return true;
      }
      return false;
    }

    String? focusedButtonText() {
      final ctx = FocusManager.instance.primaryFocus?.context;
      final button = ctx?.findAncestorWidgetOfExactType<TextButton>();
      final label = button?.child;
      return label is Text ? label.data : null;
    }

    // Keyboard-activate Retry for env-ui-1. Busy disables every
    // banner action, which drops focus; the failed retry also
    // renumbers env-ui-1 to the END of the dead list. Focus must
    // come back to env-ui-1's own Retry (now Retry 3), not be lost
    // to the scope and not land on the Retry now first (env-ui-2),
    // or the next Enter would silently retry a different letter.
    expect(await tabToFirstRetry(), isTrue);
    final keysBefore = transport.enqueueKeys.length;
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(transport.enqueueKeys.sublist(keysBefore), ['env-ui-1']);
    expect(controller.deadLetterIds, ['env-ui-2', 'env-ui-3', 'env-ui-1']);
    expect(focusedButtonText(), 'Retry',
        reason: 'focus lost after busy disabled the focused Retry');

    // Behavioural proof of WHICH Retry holds focus: Enter again
    // must retry env-ui-1 again, never env-ui-2.
    final keysBefore2 = transport.enqueueKeys.length;
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(transport.enqueueKeys.sublist(keysBefore2), ['env-ui-1']);
    expect(controller.deadLetterIds, ['env-ui-2', 'env-ui-3', 'env-ui-1']);
    expect(focusedButtonText(), 'Retry');

    // Successful retry removes the row: focus must land somewhere
    // operable (the first remaining Retry, env-ui-2), not vanish.
    transport.accepting = true;
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-2', 'env-ui-3']);
    expect(focusedButtonText(), 'Retry',
        reason: 'focus lost when the retried row disappeared');
    transport.accepting = false;
    final keysBefore3 = transport.enqueueKeys.length;
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(transport.enqueueKeys.sublist(keysBefore3), ['env-ui-2']);

    // Drain the banner by keyboard: focus follows each remaining
    // Retry, and when the last row goes it lands on Refresh —
    // operable, and never the compose field (no keyboard popup).
    transport.accepting = true;
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-3']);
    expect(focusedButtonText(), 'Retry');
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, isEmpty);
    final ctx = FocusManager.instance.primaryFocus?.context;
    final landed = ctx?.findAncestorWidgetOfExactType<IconButton>();
    expect(landed, isNotNull,
        reason: 'focus must land on Refresh when no Retry remains');
    // Pin WHICH IconButton: Send is also one, and landing there
    // would not be restoration to a safe operable target.
    expect((landed!.icon as Icon).icon, Icons.refresh);
    expect(ctx?.findAncestorWidgetOfExactType<TextField>(), isNull);
  });

  testWidgets('discard dialog focus: Cancel first, return on cancel, '
      'safe target on confirm', (tester) async {
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 2);
    await _pumpChat(tester, controller);

    String? focusedButtonText() {
      final ctx = FocusManager.instance.primaryFocus?.context;
      final button = ctx?.findAncestorWidgetOfExactType<TextButton>();
      final label = button?.child;
      return label is Text ? label.data : null;
    }

    Future<bool> tabToButton(String text) async {
      for (var i = 0; i < 16; i++) {
        await tester.sendKeyEvent(LogicalKeyboardKey.tab);
        await tester.pump();
        if (focusedButtonText() == text) return true;
      }
      return false;
    }

    // Keyboard-open Discard for env-ui-1. The dialog must open
    // with focus on Cancel, so an immediate Enter (or a repeated
    // keypress) can never confirm the destructive action.
    expect(await tabToButton('Discard'), isTrue,
        reason: 'Discard not tab-focusable');
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(find.byType(AlertDialog), findsOneWidget);
    expect(focusedButtonText(), 'Cancel',
        reason: 'discard dialog must open focused on Cancel');

    // Tab reaches the dialog Discard; Shift+Tab returns to
    // Cancel; Enter cancels and focus returns to env-ui-1's own
    // banner Discard, not lost to the scope.
    await tester.sendKeyEvent(LogicalKeyboardKey.tab);
    await tester.pump();
    expect(focusedButtonText(), 'Discard');
    await tester.sendKeyDownEvent(LogicalKeyboardKey.shiftLeft);
    await tester.sendKeyEvent(LogicalKeyboardKey.tab);
    await tester.sendKeyUpEvent(LogicalKeyboardKey.shiftLeft);
    await tester.pump();
    expect(focusedButtonText(), 'Cancel');
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(find.byType(AlertDialog), findsNothing);
    expect(controller.deadLetterIds, ['env-ui-1', 'env-ui-2']);
    expect(focusedButtonText(), 'Discard',
        reason: 'focus lost after cancelling the discard dialog');

    // Identity proof: Enter reopens, Tab+Enter confirms, and
    // env-ui-1 (not env-ui-2) is the letter discarded. Focus
    // then lands on the first remaining Retry — a safe operable
    // target, never the next Discard (one Enter from another
    // destructive dialog) and never compose.
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(find.byType(AlertDialog), findsOneWidget);
    expect(focusedButtonText(), 'Cancel');
    await tester.sendKeyEvent(LogicalKeyboardKey.tab);
    await tester.pump();
    expect(focusedButtonText(), 'Discard');
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-2']);
    expect(focusedButtonText(), 'Retry',
        reason: 'focus must land on first remaining Retry after discard');
    final keysBefore = transport.enqueueKeys.length;
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(transport.enqueueKeys.sublist(keysBefore), ['env-ui-2'],
        reason: 'focused Retry must be env-ui-2');

    // Discard the last letter by keyboard: focus lands on
    // Refresh when no banner action remains.
    expect(await tabToButton('Discard'), isTrue);
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(focusedButtonText(), 'Cancel');
    await tester.sendKeyEvent(LogicalKeyboardKey.tab);
    await tester.pump();
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, isEmpty);
    final ctx = FocusManager.instance.primaryFocus?.context;
    final landed = ctx?.findAncestorWidgetOfExactType<IconButton>();
    expect(landed, isNotNull,
        reason: 'focus must land on Refresh when banner empties');
    expect((landed!.icon as Icon).icon, Icons.refresh);
    expect(ctx?.findAncestorWidgetOfExactType<TextField>(), isNull);
  });

  testWidgets('discard journal failure and Escape return focus to Discard',
      (tester) async {
    final transport = _FlakyTransport()..permanent = true;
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
        append: (line) async {
          if (line.contains('"abandon"')) throw StateError('disk full');
          lines.add(line);
        },
      ), maxAttempts: 1),
      idGenerator: () => 'env-ui-diskfull-focus',
    );
    await expectLater(controller.send('hello'), throwsStateError);
    await _pumpChat(tester, controller);

    String? focusedButtonText() {
      final ctx = FocusManager.instance.primaryFocus?.context;
      final button = ctx?.findAncestorWidgetOfExactType<TextButton>();
      final label = button?.child;
      return label is Text ? label.data : null;
    }

    for (var i = 0; i < 16 && focusedButtonText() != 'Discard'; i++) {
      await tester.sendKeyEvent(LogicalKeyboardKey.tab);
      await tester.pump();
    }
    expect(focusedButtonText(), 'Discard');
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(focusedButtonText(), 'Cancel');
    await tester.sendKeyEvent(LogicalKeyboardKey.tab);
    await tester.pump();
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    // Journal failed: letter still dead, failure shown, and
    // focus is back on its Discard so the decision can be
    // retried by keyboard without re-tabbing from the top.
    expect(controller.deadLetterIds, ['env-ui-diskfull-focus']);
    expect(find.text('Could not discard. Try again.'), findsOneWidget);
    expect(focusedButtonText(), 'Discard',
        reason: 'focus lost after journal-failed discard');

    // Escape dismisses like Cancel and also returns focus.
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(find.byType(AlertDialog), findsOneWidget);
    await tester.sendKeyEvent(LogicalKeyboardKey.escape);
    await tester.pumpAndSettle();
    expect(find.byType(AlertDialog), findsNothing);
    expect(controller.deadLetterIds, ['env-ui-diskfull-focus']);
    expect(focusedButtonText(), 'Discard',
        reason: 'focus lost after Escape-dismissed discard dialog');
  });

  testWidgets('semantics discard cancel returns focus to compose',
      (tester) async {
    final semantics = tester.ensureSemantics();
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 1);
    await _pumpChat(tester, controller);

    // Focus sits in compose; a semantics (touch/screen-reader)
    // Discard opens the dialog without keyboard focus on the
    // banner Discard; cancelling must return focus to compose,
    // not leave it lost with the dialog route.
    await tester.tap(find.byType(TextField));
    await tester.pumpAndSettle();
    tester.semantics.tap(find.semantics.byLabel('Discard 1'));
    await tester.pumpAndSettle();
    expect(find.byType(AlertDialog), findsOneWidget);
    await tester.tap(find.widgetWithText(TextButton, 'Cancel'));
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-1']);
    final ctx = FocusManager.instance.primaryFocus?.context;
    expect(ctx?.findAncestorWidgetOfExactType<EditableText>(), isNotNull,
        reason: 'focus not returned to compose after cancel');
    semantics.dispose();
  });

  testWidgets('dispose with pending focus-node prune does not crash',
      (tester) async {
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 1);
    await _pumpChat(tester, controller);

    // Confirm a discard: the outcome schedules a post-frame prune
    // of the envelope's Retry focus node. Replace the screen
    // before that frame draws, so dispose() disposes the node
    // first — the prune callback must not dispose it again.
    await tester.tap(find.widgetWithText(TextButton, 'Discard'));
    await tester.pumpAndSettle();
    await tester.tap(find.descendant(
      of: find.byType(AlertDialog),
      matching: find.widgetWithText(TextButton, 'Discard'),
    ));
    await tester.pumpWidget(const MaterialApp(home: SizedBox()));
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, isEmpty);
    expect(tester.takeException(), isNull);
  });

  testWidgets('semantics retry activation does not steal focus',
      (tester) async {
    final semantics = tester.ensureSemantics();
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 1);
    await _pumpChat(tester, controller);

    // Focus sits in the compose field; a semantics (touch /
    // screen-reader) activation of Retry must not move it —
    // restoration is only for a Retry that held focus itself.
    await tester.tap(find.byType(TextField));
    await tester.pumpAndSettle();
    tester.semantics.tap(find.semantics.byLabel('Retry 1'));
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-1']);
    final ctx = FocusManager.instance.primaryFocus?.context;
    expect(ctx?.findAncestorWidgetOfExactType<EditableText>(), isNotNull,
        reason: 'focus was stolen from compose by a semantics retry');
    semantics.dispose();
  });

  testWidgets('numbered actions renumber to current order after retry', (
    tester,
  ) async {
    final semantics = tester.ensureSemantics();
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 3);
    await _pumpChat(tester, controller);
    expect(controller.deadLetterIds, ['env-ui-1', 'env-ui-2', 'env-ui-3']);

    // Failed retry of the first letter: it requeues, dead-letters
    // again, and lands at the END of the dead list. The numbered
    // semantics labels must follow the new order (Retry 1 is now
    // env-ui-2, Retry 3 is env-ui-1), never the stale position.
    tester.semantics.tap(find.semantics.byLabel('Retry 1'));
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-2', 'env-ui-3', 'env-ui-1']);
    expect(find.text('3 messages could not be sent'), findsOneWidget);
    expect(find.text('Still could not send'), findsOneWidget);
    for (final label in [
      'Retry 1',
      'Retry 2',
      'Retry 3',
      'Discard 1',
      'Discard 2',
      'Discard 3',
    ]) {
      expect(find.bySemanticsLabel(label), findsOneWidget, reason: label);
    }
    expect(find.bySemanticsLabel('Retry 4'), findsNothing);
    expect(find.bySemanticsLabel('Discard 4'), findsNothing);

    // Acting on the renumbered Retry 1 must retry env-ui-2 (the
    // envelope now first), proven by the idempotency key the
    // transport received — not env-ui-1 under a stale label.
    transport.accepting = true;
    final keysBefore = transport.enqueueKeys.length;
    tester.semantics.tap(find.semantics.byLabel('Retry 1'));
    await tester.pumpAndSettle();
    expect(transport.enqueueKeys.sublist(keysBefore), ['env-ui-2']);
    expect(controller.deadLetterIds, ['env-ui-3', 'env-ui-1']);

    // Success shrinks the banner: labels renumber 1..2 with no
    // stale Retry 3 / Discard 3 left behind.
    expect(find.text('2 messages could not be sent'), findsOneWidget);
    for (final label in ['Retry 1', 'Retry 2', 'Discard 1', 'Discard 2']) {
      expect(find.bySemanticsLabel(label), findsOneWidget, reason: label);
    }
    expect(find.bySemanticsLabel('Retry 3'), findsNothing);
    expect(find.bySemanticsLabel('Discard 3'), findsNothing);
    semantics.dispose();
  });

  testWidgets('dispose mid-refresh: late poll result is dropped', (
    tester,
  ) async {
    // Failure arriving after dispose must not setState on a dead
    // State or escape as an uncaught async error.
    for (final fails in [true, false]) {
      final transport = _FlakyTransport()
        ..pollFails = fails
        ..pollGate = Completer<void>();
      final controller = await _withDeadLetters(transport, 0);
      await _pumpChat(tester, controller, settle: false);
      await tester.pump();
      expect(transport.pollCalls, 1, reason: 'initial poll in flight');

      // Dispose the screen while the initial refresh is blocked.
      await tester.pumpWidget(const SizedBox());
      transport.pollGate!.complete();
      transport.pollGate = null;
      await tester.pumpAndSettle();
      expect(tester.takeException(), isNull, reason: 'pollFails=$fails');
    }

    // Coalesced trailing refresh pending at dispose: a refresh tap
    // during the gated initial poll queues one trailing poll, but
    // disposing first must cancel it — pollCalls stays 1, no poll
    // runs for a screen that no longer exists.
    final transport = _FlakyTransport()..pollGate = Completer<void>();
    final controller = await _withDeadLetters(transport, 0);
    await _pumpChat(tester, controller, settle: false);
    await tester.pump();
    expect(transport.pollCalls, 1);
    await tester.tap(find.byIcon(Icons.refresh));
    await tester.pump();
    await tester.pumpWidget(const SizedBox());
    transport.pollGate!.complete();
    transport.pollGate = null;
    await tester.pumpAndSettle();
    expect(transport.pollCalls, 1);
    expect(tester.takeException(), isNull);
  });

  testWidgets('dispose mid-retry and mid-send: no dead-State touch', (
    tester,
  ) async {
    // Mid-retry: relay accepts after the screen is gone. The
    // envelope still lands (controller outlives the screen), the
    // completion must not setState on the disposed State.
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 1);
    await _pumpChat(tester, controller);
    transport
      ..accepting = true
      ..gate = Completer<void>();
    await tester.tap(find.widgetWithText(TextButton, 'Retry'));
    await tester.pump();
    expect(find.widgetWithText(TextButton, 'Waiting'), findsOneWidget);
    await tester.pumpWidget(const SizedBox());
    transport.gate!.complete();
    transport.gate = null;
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);
    expect(controller.deadLetterIds, isEmpty);

    // Mid-send: same for a fresh compose. The accepted send must
    // not clear the (disposed) compose controller or setState.
    final transport2 = _FlakyTransport()..accepting = true;
    final controller2 = await _withDeadLetters(transport2, 0);
    await _pumpChat(tester, controller2);
    transport2.gate = Completer<void>();
    await tester.enterText(find.byType(TextField), 'gone soon');
    await tester.tap(find.byIcon(Icons.send));
    await tester.pump();
    await tester.pumpWidget(const SizedBox());
    transport2.gate!.complete();
    transport2.gate = null;
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);
    expect(controller2.outbox.pending, isEmpty);
    expect(controller2.deadLetterIds, isEmpty);
  });

  testWidgets('dispose with discard dialog open: confirm still lands', (
    tester,
  ) async {
    // The dialog is its own route: replacing the screen inside the
    // same Navigator disposes the ChatScreen State but leaves the
    // dialog up. Confirming then is an explicit user decision and
    // must abandon the letter in the controller (which outlives the
    // screen), not silently drop because the State died.
    for (final confirm in [true, false]) {
      final transport = _FlakyTransport();
      final controller = await _withDeadLetters(transport, 1);
      await _pumpChat(tester, controller);
      await tester.tap(find.widgetWithText(TextButton, 'Discard'));
      await tester.pumpAndSettle();
      expect(find.byType(AlertDialog), findsOneWidget);

      await tester.pumpWidget(
        MaterialApp(
          locale: const Locale('en'),
          supportedLocales: AppLocalizations.supportedLocales,
          localizationsDelegates: const [
            AppLocalizations.delegate,
            GlobalMaterialLocalizations.delegate,
            GlobalWidgetsLocalizations.delegate,
            GlobalCupertinoLocalizations.delegate,
          ],
          theme: ThemeData(brightness: Brightness.dark, useMaterial3: true),
          home: const SizedBox(),
        ),
      );
      await tester.pumpAndSettle();
      expect(find.byType(ChatScreen), findsNothing);
      expect(find.byType(AlertDialog), findsOneWidget);

      await tester.tap(
        find.descendant(
          of: find.byType(AlertDialog),
          matching: find.widgetWithText(
            TextButton,
            confirm ? 'Discard' : 'Cancel',
          ),
        ),
      );
      await tester.pumpAndSettle();
      expect(tester.takeException(), isNull, reason: 'confirm=$confirm');
      expect(
        controller.deadLetterIds,
        confirm ? isEmpty : hasLength(1),
        reason: 'confirm=$confirm',
      );
    }
  });

  testWidgets('discard failure after dispose surfaces on next screen', (
    tester,
  ) async {
    // Confirming the dialog after the screen is disposed is an
    // explicit user decision; if the journal append then fails,
    // the letter stays dead and the failure must not vanish with
    // the dead State — the next screen shows it as a live region.
    final transport = _FlakyTransport()..permanent = true;
    final lines = <String>[];
    var failAbandon = true;
    final identity = DeviceIdentity.generate();
    final controller = ChatController(
      transport: transport,
      identity: identity,
      peerPublicKeyB64: identity.publicKeyB64,
      myQueue: 'me',
      peerQueue: 'peer',
      outbox: DurableOutbox((
        read: () => List.of(lines),
        append: (line) async {
          if (failAbandon && line.contains('"abandon"')) {
            throw StateError('disk full');
          }
          lines.add(line);
        },
      ), maxAttempts: 1),
      idGenerator: () => 'env-ui-abandon-dispose',
    );
    await expectLater(controller.send('hello'), throwsStateError);
    await _pumpChat(tester, controller);
    await tester.tap(find.widgetWithText(TextButton, 'Discard'));
    await tester.pumpAndSettle();
    expect(find.byType(AlertDialog), findsOneWidget);

    // Dispose the screen; the dialog route survives.
    await tester.pumpWidget(
      MaterialApp(
        locale: const Locale('en'),
        supportedLocales: AppLocalizations.supportedLocales,
        localizationsDelegates: const [
          AppLocalizations.delegate,
          GlobalMaterialLocalizations.delegate,
          GlobalWidgetsLocalizations.delegate,
          GlobalCupertinoLocalizations.delegate,
        ],
        theme: ThemeData(brightness: Brightness.dark, useMaterial3: true),
        home: const SizedBox(),
      ),
    );
    await tester.pumpAndSettle();
    expect(find.byType(ChatScreen), findsNothing);
    await tester.tap(
      find.descendant(
        of: find.byType(AlertDialog),
        matching: find.widgetWithText(TextButton, 'Discard'),
      ),
    );
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);
    expect(controller.deadLetterIds, ['env-ui-abandon-dispose']);
    expect(controller.hasAbandonFailure, isTrue);

    // Next screen: banner plus announced discard failure.
    await _pumpChat(tester, controller);
    expect(find.text('1 message could not be sent'), findsOneWidget);
    expect(find.text('Could not discard. Try again.'), findsOneWidget);
    final semantics = tester.ensureSemantics();
    expect(
      tester.getSemantics(find.text('Could not discard. Try again.')),
      matchesSemantics(
        label: 'Could not discard. Try again.',
        isLiveRegion: true,
      ),
    );
    semantics.dispose();

    // Store recovers: discarding now clears letter and notice, and
    // a further remount does not resurrect a stale failure.
    failAbandon = false;
    await tester.tap(find.widgetWithText(TextButton, 'Discard'));
    await tester.pumpAndSettle();
    await tester.tap(
      find.descendant(
        of: find.byType(AlertDialog),
        matching: find.widgetWithText(TextButton, 'Discard'),
      ),
    );
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, isEmpty);
    expect(controller.hasAbandonFailure, isFalse);
    expect(find.text('Could not discard. Try again.'), findsNothing);
    await tester.pumpWidget(const SizedBox());
    await _pumpChat(tester, controller);
    expect(find.text('Could not discard. Try again.'), findsNothing);
    expect(tester.takeException(), isNull);
  });

  testWidgets('multi-letter discard failure aggregate in UI', (tester) async {
    // Two letters whose confirmed discards both journal-failed
    // before this screen mounted: one aggregate notice. Discarding
    // the first successfully must NOT clear it while the second
    // letter's failure stands; discarding the second clears it.
    final transport = _FlakyTransport()..permanent = true;
    final lines = <String>[];
    var failAbandon = true;
    var next = 0;
    final identity = DeviceIdentity.generate();
    final controller = ChatController(
      transport: transport,
      identity: identity,
      peerPublicKeyB64: identity.publicKeyB64,
      myQueue: 'me',
      peerQueue: 'peer',
      outbox: DurableOutbox((
        read: () => List.of(lines),
        append: (line) async {
          if (failAbandon && line.contains('"abandon"')) {
            throw StateError('disk full');
          }
          lines.add(line);
        },
      ), maxAttempts: 1),
      idGenerator: () => 'env-ui-multi-${++next}',
    );
    await expectLater(controller.send('one'), throwsStateError);
    await expectLater(controller.send('two'), throwsStateError);
    for (final id in ['env-ui-multi-1', 'env-ui-multi-2']) {
      await expectLater(controller.abandonDeadLetter(id), throwsStateError);
    }
    expect(controller.abandonFailureIds, [
      'env-ui-multi-1',
      'env-ui-multi-2',
    ]);

    await _pumpChat(tester, controller);
    expect(find.text('Could not discard. Try again.'), findsOneWidget);

    Future<void> discardFirstRow() async {
      await tester.tap(find.widgetWithText(TextButton, 'Discard').first);
      await tester.pumpAndSettle();
      await tester.tap(
        find.descendant(
          of: find.byType(AlertDialog),
          matching: find.widgetWithText(TextButton, 'Discard'),
        ),
      );
      await tester.pumpAndSettle();
    }

    failAbandon = false;
    await discardFirstRow();
    expect(controller.deadLetterIds, ['env-ui-multi-2']);
    expect(controller.abandonFailureIds, ['env-ui-multi-2']);
    // Aggregate: second letter's failure keeps the notice up.
    expect(find.text('Could not discard. Try again.'), findsOneWidget);

    await discardFirstRow();
    expect(controller.deadLetterIds, isEmpty);
    expect(controller.abandonFailureIds, isEmpty);
    expect(find.text('Could not discard. Try again.'), findsNothing);
    expect(tester.takeException(), isNull);
  });

  testWidgets('discard dialog cannot stack on rapid double tap', (
    tester,
  ) async {
    // Two Discard taps landing before the dialog route builds must
    // open one dialog, not two stacked confirmations (confirming
    // both would abandon once, then report a spurious failure).
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 1);
    await _pumpChat(tester, controller);

    final discard = find.widgetWithText(TextButton, 'Discard');
    final center = tester.getCenter(discard);
    final first = await tester.startGesture(center);
    await first.up();
    final second = await tester.startGesture(center);
    await second.up();
    await tester.pumpAndSettle();
    expect(find.byType(AlertDialog), findsOneWidget);

    // Cancel releases the guard: Discard opens the dialog again.
    await tester.tap(
      find.descendant(
        of: find.byType(AlertDialog),
        matching: find.widgetWithText(TextButton, 'Cancel'),
      ),
    );
    await tester.pumpAndSettle();
    expect(find.byType(AlertDialog), findsNothing);
    expect(controller.deadLetterIds, hasLength(1));
    await tester.tap(discard);
    await tester.pumpAndSettle();
    expect(find.byType(AlertDialog), findsOneWidget);
  });

  test('controller holds send failure until a later success', () async {
    // Recorded before rethrow for every failure shape; cleared by
    // send success, accepted retry, and successful discard — the
    // same points a mounted screen clears its notice, so a remount
    // neither loses a standing failure nor resurrects a resolved
    // one. Empty text is a caller bug, never recorded.
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 0);
    expect(controller.hasSendFailure, isFalse);
    await expectLater(controller.send('  '), throwsArgumentError);
    expect(controller.hasSendFailure, isFalse);

    // Relay refuses: dead-lettered, failure held.
    await expectLater(controller.send('one'), throwsStateError);
    expect(controller.hasSendFailure, isTrue);
    expect(controller.deadLetterIds, ['env-ui-1']);

    // A failed retry does not clear it; an accepted one does.
    expect(await controller.retryDeadLetter('env-ui-1'), isFalse);
    expect(controller.hasSendFailure, isTrue);
    transport.accepting = true;
    expect(await controller.retryDeadLetter('env-ui-1'), isTrue);
    expect(controller.hasSendFailure, isFalse);

    // Journal failure at enqueue: never queued, still held (no
    // banner would ever mention this message).
    final lines = <String>[];
    final identity = DeviceIdentity.generate();
    final journalFail = ChatController(
      transport: transport,
      identity: identity,
      peerPublicKeyB64: identity.publicKeyB64,
      myQueue: 'me',
      peerQueue: 'peer',
      outbox: DurableOutbox((
        read: () => List.of(lines),
        append: (line) async => throw StateError('disk full'),
      ), maxAttempts: 1),
      idGenerator: () => 'env-ui-journal',
    );
    await expectLater(journalFail.send('lost'), throwsStateError);
    expect(journalFail.hasSendFailure, isTrue);
    expect(journalFail.deadLetterIds, isEmpty);
    expect(journalFail.outbox.pending, isEmpty);

    // Successful discard clears; failed discard does not.
    transport.accepting = false;
    await expectLater(controller.send('two'), throwsStateError);
    expect(controller.hasSendFailure, isTrue);
    expect(await controller.abandonDeadLetter('env-ui-2'), isTrue);
    expect(controller.hasSendFailure, isFalse);

    // A successful send clears a standing failure (the screen
    // clears its local flag at send start, so only this
    // controller assertion proves no stale resurrection on
    // remount after a successful send).
    await expectLater(controller.send('three'), throwsStateError);
    expect(controller.hasSendFailure, isTrue);
    transport.accepting = true;
    await controller.send('four');
    expect(controller.hasSendFailure, isFalse);

    // A journal-failed discard leaves the standing failure up.
    final lines2 = <String>[];
    final discardFail = ChatController(
      transport: _FlakyTransport(),
      identity: identity,
      peerPublicKeyB64: identity.publicKeyB64,
      myQueue: 'me',
      peerQueue: 'peer',
      outbox: DurableOutbox((
        read: () => List.of(lines2),
        append: (line) async {
          if (line.contains('"abandon"')) throw StateError('disk full');
          lines2.add(line);
        },
      ), maxAttempts: 1),
      idGenerator: () => 'env-ui-discard-fail',
    );
    await expectLater(discardFail.send('five'), throwsStateError);
    expect(discardFail.hasSendFailure, isTrue);
    await expectLater(discardFail.abandonDeadLetter('env-ui-discard-fail'), throwsStateError);
    expect(discardFail.hasSendFailure, isTrue);
  });

  testWidgets('send failure after dispose surfaces on next screen', (
    tester,
  ) async {
    // The flush outlives the State: disposing mid-send and then
    // failing must not vanish — the next screen shows the
    // live-region send-failure notice (and the dead-letter
    // banner), and resolving the letter clears both for good.
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 0);
    await _pumpChat(tester, controller);
    transport.gate = Completer<void>();
    await tester.enterText(find.byType(TextField), 'gone then failed');
    await tester.tap(find.byIcon(Icons.send));
    await tester.pump();
    await tester.pumpWidget(const SizedBox());
    transport.gate!.complete();
    transport.gate = null;
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);
    expect(controller.deadLetterIds, ['env-ui-1']);
    expect(controller.hasSendFailure, isTrue);

    await _pumpChat(tester, controller);
    expect(find.text('1 message could not be sent'), findsOneWidget);
    // Two 'Could not send' texts: the standalone failure notice
    // (first, live region) and the banner row's generic label.
    expect(find.text('Could not send'), findsNWidgets(2));
    final semantics = tester.ensureSemantics();
    expect(
      tester.getSemantics(find.text('Could not send').first),
      matchesSemantics(label: 'Could not send', isLiveRegion: true),
    );
    semantics.dispose();

    // Relay recovers: retry acceptance clears letter and notice,
    // and a further remount does not resurrect a stale failure.
    transport.accepting = true;
    await tester.tap(find.widgetWithText(TextButton, 'Retry'));
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, isEmpty);
    expect(controller.hasSendFailure, isFalse);
    expect(find.text('Could not send'), findsNothing);
    await tester.pumpWidget(const SizedBox());
    await _pumpChat(tester, controller);
    expect(find.text('Could not send'), findsNothing);
    expect(tester.takeException(), isNull);
  });

  test('controller holds retry failure until that letter resolves',
      () async {
    // Recorded on re-dead-letter and on journal throw (incl. the
    // stranded-pending case with no banner); aggregate per letter,
    // so resolving one never clears another's standing failure;
    // a no-op retry of a non-dead id records nothing.
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 2);
    expect(controller.hasRetryFailure, isFalse);
    expect(await controller.retryDeadLetter('env-ui-nope'), isFalse);
    expect(controller.hasRetryFailure, isFalse);

    // Both retries refused again: both held, dead order.
    expect(await controller.retryDeadLetter('env-ui-1'), isFalse);
    expect(await controller.retryDeadLetter('env-ui-2'), isFalse);
    expect(controller.retryFailureIds, ['env-ui-1', 'env-ui-2']);

    // Accepting one keeps the other's failure up; discarding the
    // other clears the aggregate.
    transport.accepting = true;
    expect(await controller.retryDeadLetter('env-ui-1'), isTrue);
    expect(controller.retryFailureIds, ['env-ui-2']);
    expect(await controller.abandonDeadLetter('env-ui-2'), isTrue);
    expect(controller.hasRetryFailure, isFalse);

    // Journal throw after the requeue append: letter stranded
    // pending (no banner), failure still held; a later send flush
    // accepting it clears the record.
    final lines = <String>[];
    var failAttemptAppend = false;
    var failRequeueAppend = false;
    var nextId = 0;
    final identity = DeviceIdentity.generate();
    final stranded = ChatController(
      transport: _FlakyTransport(),
      identity: identity,
      peerPublicKeyB64: identity.publicKeyB64,
      myQueue: 'me',
      peerQueue: 'peer',
      outbox: DurableOutbox((
        read: () => List.of(lines),
        append: (line) async {
          if (failAttemptAppend && line.contains('"attempt"')) {
            throw StateError('disk full');
          }
          if (failRequeueAppend && line.contains('"requeue"')) {
            throw StateError('disk full');
          }
          lines.add(line);
        },
      ), maxAttempts: 1),
      idGenerator: () => 'env-ui-stranded-${++nextId}',
    );
    await expectLater(stranded.send('hello'), throwsStateError);
    // Requeue append itself throws: letter stays dead, held.
    failRequeueAppend = true;
    await expectLater(
      stranded.retryDeadLetter('env-ui-stranded-1'),
      throwsStateError,
    );
    expect(stranded.deadLetterIds, ['env-ui-stranded-1']);
    expect(stranded.retryFailureIds, ['env-ui-stranded-1']);
    failRequeueAppend = false;
    failAttemptAppend = true;
    await expectLater(
      stranded.retryDeadLetter('env-ui-stranded-1'),
      throwsStateError,
    );
    expect(stranded.deadLetterIds, isEmpty);
    expect(stranded.outbox.pending.keys, ['env-ui-stranded-1']);
    expect(stranded.retryFailureIds, ['env-ui-stranded-1']);
    failAttemptAppend = false;
    (stranded.transport as _FlakyTransport).accepting = true;
    await stranded.send('again');
    expect(stranded.hasRetryFailure, isFalse);
    expect(stranded.outbox.pending, isEmpty);
  });

  testWidgets('retry failure after dispose surfaces on next screen', (
    tester,
  ) async {
    // The flush outlives the State: disposing mid-retry and then
    // failing must not vanish — the next screen shows the
    // live-region retry-failure notice with the banner, and
    // resolving the letter clears both for good.
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 1);
    await _pumpChat(tester, controller);
    transport.gate = Completer<void>();
    await tester.tap(find.widgetWithText(TextButton, 'Retry'));
    await tester.pump();
    await tester.pumpWidget(const SizedBox());
    transport.gate!.complete();
    transport.gate = null;
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);
    expect(controller.deadLetterIds, ['env-ui-1']);
    expect(controller.hasRetryFailure, isTrue);

    await _pumpChat(tester, controller);
    expect(find.text('1 message could not be sent'), findsOneWidget);
    expect(find.text('Still could not send'), findsOneWidget);
    final semantics = tester.ensureSemantics();
    expect(
      tester.getSemantics(find.text('Still could not send')),
      matchesSemantics(label: 'Still could not send', isLiveRegion: true),
    );
    semantics.dispose();

    // Relay recovers: retry acceptance clears letter and notice,
    // and a further remount does not resurrect a stale failure.
    transport.accepting = true;
    await tester.tap(find.widgetWithText(TextButton, 'Retry'));
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, isEmpty);
    expect(controller.hasRetryFailure, isFalse);
    expect(find.text('Still could not send'), findsNothing);
    await tester.pumpWidget(const SizedBox());
    await _pumpChat(tester, controller);
    expect(find.text('Still could not send'), findsNothing);
    expect(tester.takeException(), isNull);
  });

  testWidgets('retry failure aggregate survives partial resolution', (
    tester,
  ) async {
    // Two letters with standing retry failures: accepting one in
    // the UI keeps the notice up for the other, and a successful
    // send that does not touch the still-dead letter must not
    // clear it either (outcome re-derives from the controller).
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 2);
    expect(await controller.retryDeadLetter('env-ui-1'), isFalse);
    expect(await controller.retryDeadLetter('env-ui-2'), isFalse);
    await _pumpChat(tester, controller);
    expect(find.text('Still could not send'), findsOneWidget);

    transport.accepting = true;
    await tester.tap(find.widgetWithText(TextButton, 'Retry').first);
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, hasLength(1));
    expect(controller.hasRetryFailure, isTrue);
    expect(find.text('Still could not send'), findsOneWidget);

    await tester.enterText(find.byType(TextField), 'fresh');
    await tester.tap(find.byIcon(Icons.send));
    await tester.pumpAndSettle();
    expect(find.text('fresh'), findsOneWidget);
    expect(controller.hasRetryFailure, isTrue);
    expect(find.text('Still could not send'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  test('controller holds refresh failure until a poll succeeds', () async {
    // Recorded before rethrowing, cleared only by a demonstrably
    // successful poll, and a later failure holds again (not a
    // one-shot).
    final transport = _FlakyTransport()..pollFails = true;
    final controller = await _withDeadLetters(transport, 0);
    expect(controller.hasRefreshFailure, isFalse);
    await expectLater(
      controller.poll(),
      throwsA(isA<RelayTransportException>()),
    );
    expect(controller.hasRefreshFailure, isTrue);
    transport.pollFails = false;
    await controller.poll();
    expect(controller.hasRefreshFailure, isFalse);
    transport.pollFails = true;
    await expectLater(
      controller.poll(),
      throwsA(isA<RelayTransportException>()),
    );
    expect(controller.hasRefreshFailure, isTrue);
  });

  testWidgets('refresh failure after dispose surfaces on next screen', (
    tester,
  ) async {
    // The poll outlives the State: disposing mid-refresh and then
    // failing must not vanish — the next screen shows the
    // live-region refresh notice from the held failure even while
    // its own first poll is still in flight, and a successful
    // refresh clears it for good.
    final transport = _FlakyTransport()
      ..pollFails = true
      ..pollGate = Completer<void>();
    final controller = await _withDeadLetters(transport, 0);
    await _pumpChat(tester, controller, settle: false);
    await tester.pump();
    expect(transport.pollCalls, 1, reason: 'initial poll in flight');
    await tester.pumpWidget(const SizedBox());
    transport.pollGate!.complete();
    transport.pollGate = null;
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);
    expect(controller.hasRefreshFailure, isTrue);

    // Remount with the first poll gated: the notice is seeded
    // from the held failure, visible before that poll completes.
    transport.pollGate = Completer<void>();
    await _pumpChat(tester, controller, settle: false);
    await tester.pump();
    expect(find.text('Could not refresh. Try again.'), findsOneWidget);
    final semantics = tester.ensureSemantics();
    expect(
      tester.getSemantics(find.text('Could not refresh. Try again.')),
      matchesSemantics(
        label: 'Could not refresh. Try again.',
        isLiveRegion: true,
      ),
    );
    semantics.dispose();
    transport.pollGate!.complete();
    transport.pollGate = null;
    await tester.pumpAndSettle();
    expect(find.text('Could not refresh. Try again.'), findsOneWidget);

    // Relay back: refresh success clears held failure and notice,
    // and a further remount does not resurrect it.
    transport.pollFails = false;
    await tester.tap(find.byIcon(Icons.refresh));
    await tester.pumpAndSettle();
    expect(controller.hasRefreshFailure, isFalse);
    expect(find.text('Could not refresh. Try again.'), findsNothing);
    await tester.pumpWidget(const SizedBox());
    await _pumpChat(tester, controller);
    expect(find.text('Could not refresh. Try again.'), findsNothing);
    expect(tester.takeException(), isNull);
  });

  testWidgets('external recovery re-derives every held notice', (
    tester,
  ) async {
    // A recovery completing outside this screen's own actions
    // (here: a direct controller retry, standing in for a
    // background flush reconciled at poll) clears the held
    // failures on the controller; the mounted screen must settle
    // all of its notices from that outcome alone, with no
    // refresh tap — not just the refresh notice.
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 1);
    expect(await controller.retryDeadLetter('env-ui-1'), isFalse);
    await _pumpChat(tester, controller);
    // Send failure (the setup send) and retry failure both up;
    // the banner row also reads 'Could not send', so the
    // standalone notice makes two.
    expect(find.text('Could not send'), findsNWidgets(2));
    expect(find.text('Still could not send'), findsOneWidget);

    transport.accepting = true;
    expect(await controller.retryDeadLetter('env-ui-1'), isTrue);
    expect(controller.hasSendFailure, isFalse);
    expect(controller.hasRetryFailure, isFalse);
    await tester.pump();
    // Settled live by the outcome: no refresh tap needed.
    expect(find.text('Still could not send'), findsNothing);
    expect(find.text('Could not send'), findsNothing);

    await tester.tap(find.byIcon(Icons.refresh));
    await tester.pumpAndSettle();
    expect(find.text('Still could not send'), findsNothing);
    expect(find.text('Could not send'), findsNothing);
    expect(find.text('1 message could not be sent'), findsNothing);
    expect(tester.takeException(), isNull);
  });

  testWidgets('remount during recovery flight settles stale notices', (
    tester,
  ) async {
    // A retry recovery started before the remount is still in
    // flight when the new screen seeds its notices and completes
    // its first poll. When the recovery then lands, the mounted
    // screen must clear the stale notices (and show the bubble)
    // from that outcome alone — no refresh tap, no second remount.
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 1);
    expect(await controller.retryDeadLetter('env-ui-1'), isFalse);
    await _pumpChat(tester, controller);
    expect(find.text('Still could not send'), findsOneWidget);
    await tester.pumpWidget(const SizedBox());

    transport.accepting = true;
    transport.gate = Completer<void>();
    final recovery = controller.retryDeadLetter('env-ui-1');
    await tester.pump();
    // Remount mid-flight: seeded notices up, first poll completes
    // while the recovery is still gated.
    await _pumpChat(tester, controller);
    expect(find.text('Still could not send'), findsOneWidget);
    expect(controller.hasRetryFailure, isTrue);

    transport.gate!.complete();
    transport.gate = null;
    expect(await recovery, isTrue);
    await tester.pump();
    expect(controller.hasRetryFailure, isFalse);
    expect(controller.hasSendFailure, isFalse);
    expect(find.text('Still could not send'), findsNothing);
    expect(find.text('Could not send'), findsNothing);
    expect(find.text('1 message could not be sent'), findsNothing);
    expect(find.text('msg 0'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('failure landing after remount raises its notice live', (
    tester,
  ) async {
    // The mirror image: a retry started before the remount fails
    // after the new screen's seed and first poll. The retry
    // notice must appear from that outcome alone, not wait for
    // the next refresh or remount.
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 1);
    await _pumpChat(tester, controller);
    // Setup send failure up; no retry attempted yet.
    expect(find.text('Still could not send'), findsNothing);
    await tester.pumpWidget(const SizedBox());

    transport.gate = Completer<void>();
    final attempt = controller.retryDeadLetter('env-ui-1');
    await tester.pump();
    await _pumpChat(tester, controller);
    expect(find.text('Still could not send'), findsNothing);
    expect(controller.hasRetryFailure, isFalse);

    transport.gate!.complete();
    transport.gate = null;
    expect(await attempt, isFalse);
    await tester.pump();
    expect(controller.hasRetryFailure, isTrue);
    expect(find.text('Still could not send'), findsOneWidget);
    expect(find.text('1 message could not be sent'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('controller swap re-seeds notices, old one cannot touch', (
    tester,
  ) async {
    final transportA = _FlakyTransport();
    final controllerA = await _withDeadLetters(transportA, 1);
    expect(await controllerA.retryDeadLetter('env-ui-1'), isFalse);
    await _pumpChat(tester, controllerA);
    expect(find.text('Still could not send'), findsOneWidget);
    expect(controllerA.noticeListenerCount, 1);

    // Same screen position, clean controller: held failures of A
    // describe another conversation and must not carry over.
    final transportB = _FlakyTransport();
    final controllerB = await _withDeadLetters(transportB, 0);
    await _pumpChat(tester, controllerB);
    expect(controllerA.noticeListenerCount, 0, reason: 'swap unsubscribes');
    expect(controllerB.noticeListenerCount, 1);
    expect(find.text('Still could not send'), findsNothing);
    expect(find.text('Could not send'), findsNothing);
    expect(find.text('1 message could not be sent'), findsNothing);

    // A later outcome on A must not touch the screen now bound
    // to B (its listener was removed at the swap).
    transportA.accepting = true;
    expect(await controllerA.retryDeadLetter('env-ui-1'), isTrue);
    await tester.pump();
    expect(find.text('Still could not send'), findsNothing);
    expect(find.text('msg 0'), findsNothing);
    await tester.pumpWidget(const SizedBox());
    expect(controllerB.noticeListenerCount, 0, reason: 'dispose unsubscribes');
    expect(tester.takeException(), isNull);
  });

  testWidgets('swap during busy retry drops snapshot, old outcome inert',
      (tester) async {
    final transportA = _FlakyTransport();
    final controllerA = await _withDeadLetters(transportA, 2);
    await _pumpChat(tester, controllerA);
    expect(find.text('2 messages could not be sent'), findsOneWidget);

    // Retry on A blocks in flight: snapshot frozen, row Waiting.
    transportA.gate = Completer<void>();
    await tester.tap(find.text('Retry').first);
    await tester.pump();
    expect(find.text('Waiting'), findsOneWidget);

    // Swap to B (1 dead letter) mid-flight: A's frozen 2-row
    // snapshot and busy state must not cover B.
    final transportB = _FlakyTransport();
    final controllerB = await _withDeadLetters(transportB, 1);
    await _pumpChat(tester, controllerB);
    expect(find.text('2 messages could not be sent'), findsNothing);
    expect(find.text('1 message could not be sent'), findsOneWidget);
    expect(find.text('Waiting'), findsNothing);
    expect(find.text('Retry'), findsOneWidget);

    // Start B's own retry, gated. Then A's flight lands as a
    // failure: it must not clear B's busy state or raise A's
    // failure notice over B.
    transportB.accepting = true;
    transportB.gate = Completer<void>();
    await tester.tap(find.text('Retry'));
    await tester.pump();
    expect(find.text('Waiting'), findsOneWidget);
    transportA.gate!.complete();
    transportA.gate = null;
    await tester.pump();
    await tester.pump();
    expect(controllerA.hasRetryFailure, isTrue);
    expect(find.text('Waiting'), findsOneWidget,
        reason: "A's outcome must not clear B's busy flight");
    expect(find.text('Still could not send'), findsNothing);
    expect(find.text('1 message could not be sent'), findsOneWidget);

    // B's flight lands accepted: banner clears, no stale notice.
    transportB.gate!.complete();
    transportB.gate = null;
    await tester.pumpAndSettle();
    expect(find.text('1 message could not be sent'), findsNothing);
    expect(find.text('Still could not send'), findsNothing);
    expect(tester.takeException(), isNull);
  });

  testWidgets('swap during busy send keeps new draft, busy cleared',
      (tester) async {
    final transportA = _FlakyTransport()..accepting = true;
    final controllerA = await _withDeadLetters(transportA, 0);
    await _pumpChat(tester, controllerA);
    transportA.gate = Completer<void>();
    await tester.enterText(find.byType(TextField), 'hello A');
    await tester.tap(find.byIcon(Icons.send));
    await tester.pump();

    final transportB = _FlakyTransport();
    final controllerB = await _withDeadLetters(transportB, 0);
    await _pumpChat(tester, controllerB);
    // A's text does not carry into B's compose field.
    expect(find.text('hello A'), findsNothing);
    // B is not busy with A's flight: its send action is enabled.
    final sendButton = tester.widget<IconButton>(
      find.ancestor(
        of: find.byIcon(Icons.send),
        matching: find.byType(IconButton),
      ),
    );
    expect(sendButton.onPressed, isNotNull);
    await tester.enterText(find.byType(TextField), 'draft B');

    // A's send lands accepted; it must not clear B's draft or
    // raise notices over B.
    transportA.gate!.complete();
    transportA.gate = null;
    await tester.pumpAndSettle();
    expect(find.text('draft B'), findsOneWidget);
    expect(find.text('Could not send'), findsNothing);
    expect(controllerB.messages, isEmpty);
    expect(tester.takeException(), isNull);
  });

  testWidgets('swap away and back during busy send restores flight and drafts',
      (tester) async {
    final transportA = _FlakyTransport()..accepting = true;
    final controllerA = await _withDeadLetters(transportA, 0);
    await _pumpChat(tester, controllerA);
    transportA.gate = Completer<void>();
    await tester.enterText(find.byType(TextField), 'hello A');
    await tester.tap(find.byIcon(Icons.send));
    await tester.pump();
    expect(transportA.enqueueCalls, 1);

    final transportB = _FlakyTransport();
    final controllerB = await _withDeadLetters(transportB, 0);
    await _pumpChat(tester, controllerB);
    await tester.enterText(find.byType(TextField), 'draft B');

    // Swap back while A's send is still gated: A's flight owns
    // busy again (no second send startable) and each
    // conversation's compose text is its own.
    await _pumpChat(tester, controllerA);
    expect(find.text('hello A'), findsOneWidget);
    expect(find.text('draft B'), findsNothing);
    final sendButton = tester.widget<IconButton>(
      find.ancestor(
        of: find.byIcon(Icons.send),
        matching: find.byType(IconButton),
      ),
    );
    expect(sendButton.onPressed, isNull, reason: 'send flight restored on A');

    // An edit made after the restore is a new draft; the
    // restored flight landing accepted must not eat it.
    await tester.enterText(find.byType(TextField), 'next A');
    transportA.gate!.complete();
    transportA.gate = null;
    await tester.pumpAndSettle();
    expect(find.text('next A'), findsOneWidget);
    expect(find.text('Could not send'), findsNothing);
    expect(transportA.enqueueCalls, 1, reason: 'no duplicate send');

    // B's draft survived the round-trip too.
    await _pumpChat(tester, controllerB);
    expect(find.text('draft B'), findsOneWidget);
    expect(find.text('next A'), findsNothing);
    expect(tester.takeException(), isNull);
  });

  testWidgets('send settled while swapped away does not resurrect its text',
      (tester) async {
    final transportA = _FlakyTransport()..accepting = true;
    final controllerA = await _withDeadLetters(transportA, 0);
    await _pumpChat(tester, controllerA);
    transportA.gate = Completer<void>();
    await tester.enterText(find.byType(TextField), 'hello A');
    await tester.tap(find.byIcon(Icons.send));
    await tester.pump();

    final transportB = _FlakyTransport();
    final controllerB = await _withDeadLetters(transportB, 0);
    await _pumpChat(tester, controllerB);
    transportA.gate!.complete();
    transportA.gate = null;
    await tester.pumpAndSettle();

    await _pumpChat(tester, controllerA);
    // The accepted message bubble also reads 'hello A', so pin
    // the compose field itself.
    expect(
        tester.widget<TextField>(find.byType(TextField)).controller!.text,
        isEmpty,
        reason: 'accepted send text must not come back as a draft');
    final sendButton = tester.widget<IconButton>(
      find.ancestor(
        of: find.byIcon(Icons.send),
        matching: find.byType(IconButton),
      ),
    );
    expect(sendButton.onPressed, isNotNull, reason: 'no stale busy on A');
    expect(tester.takeException(), isNull);
  });

  testWidgets('identical draft retyped after round-trip survives send landing',
      (tester) async {
    final transportA = _FlakyTransport()..accepting = true;
    final controllerA = await _withDeadLetters(transportA, 0);
    await _pumpChat(tester, controllerA);
    transportA.gate = Completer<void>();
    await tester.enterText(find.byType(TextField), 'hello A');
    await tester.tap(find.byIcon(Icons.send));
    await tester.pump();
    expect(transportA.enqueueCalls, 1);

    final transportB = _FlakyTransport();
    final controllerB = await _withDeadLetters(transportB, 0);
    await _pumpChat(tester, controllerB);
    await tester.enterText(find.byType(TextField), 'draft B');
    await _pumpChat(tester, controllerA);
    expect(find.text('hello A'), findsOneWidget);

    // Delete and retype exactly the sent text: this is a new
    // draft that happens to read the same, not the sent draft.
    await tester.enterText(find.byType(TextField), '');
    await tester.enterText(find.byType(TextField), 'hello A');
    final compose =
        tester.widget<TextField>(find.byType(TextField)).controller!;
    compose.selection = const TextSelection(baseOffset: 2, extentOffset: 5);

    transportA.gate!.complete();
    transportA.gate = null;
    await tester.pumpAndSettle();
    expect(compose.text, 'hello A',
        reason: 'identical retyped draft must not be eaten by the '
            'accepted send it merely resembles');
    expect(compose.selection,
        const TextSelection(baseOffset: 2, extentOffset: 5));
    expect(transportA.enqueueCalls, 1, reason: 'no duplicate send');
    expect(find.text('Could not send'), findsNothing);
    expect(tester.takeException(), isNull);
  });

  testWidgets('identical draft retyped before swap survives landing away',
      (tester) async {
    final transportA = _FlakyTransport()..accepting = true;
    final controllerA = await _withDeadLetters(transportA, 0);
    await _pumpChat(tester, controllerA);
    transportA.gate = Completer<void>();
    await tester.enterText(find.byType(TextField), 'hello A');
    await tester.tap(find.byIcon(Icons.send));
    await tester.pump();
    expect(transportA.enqueueCalls, 1);

    // Same text, new draft, typed while the send is in flight.
    await tester.enterText(find.byType(TextField), '');
    await tester.enterText(find.byType(TextField), 'hello A');

    final transportB = _FlakyTransport();
    final controllerB = await _withDeadLetters(transportB, 0);
    await _pumpChat(tester, controllerB);
    transportA.gate!.complete();
    transportA.gate = null;
    await tester.pumpAndSettle();

    await _pumpChat(tester, controllerA);
    expect(
        tester.widget<TextField>(find.byType(TextField)).controller!.text,
        'hello A',
        reason: 'accepted-while-away cleanup must remove only the '
            'sent draft, not an identical newer draft');
    expect(transportA.enqueueCalls, 1, reason: 'no duplicate send');
    expect(tester.takeException(), isNull);
  });

  testWidgets('identical draft retyped after empty round-trip survives',
      (tester) async {
    final transportA = _FlakyTransport()..accepting = true;
    final controllerA = await _withDeadLetters(transportA, 0);
    await _pumpChat(tester, controllerA);
    transportA.gate = Completer<void>();
    await tester.enterText(find.byType(TextField), 'hello A');
    await tester.tap(find.byIcon(Icons.send));
    await tester.pump();
    expect(transportA.enqueueCalls, 1);

    // Delete the sent text, swap away with an empty draft and
    // back, then retype it identically. The empty round-trip
    // must not reset the draft revision onto the sent one.
    await tester.enterText(find.byType(TextField), '');
    final transportB = _FlakyTransport();
    final controllerB = await _withDeadLetters(transportB, 0);
    await _pumpChat(tester, controllerB);
    await _pumpChat(tester, controllerA);
    await tester.enterText(find.byType(TextField), 'hello A');

    transportA.gate!.complete();
    transportA.gate = null;
    await tester.pumpAndSettle();
    expect(
        tester.widget<TextField>(find.byType(TextField)).controller!.text,
        'hello A',
        reason: 'empty-draft round-trip must not resurrect the '
            'sent revision for an identical retyped draft');
    expect(transportA.enqueueCalls, 1, reason: 'no duplicate send');
    expect(tester.takeException(), isNull);
  });

  testWidgets('send failing while swapped away keeps its draft on return',
      (tester) async {
    final transportA = _FlakyTransport(); // relay down: send fails
    final controllerA = await _withDeadLetters(transportA, 0);
    await _pumpChat(tester, controllerA);
    transportA.gate = Completer<void>();
    await tester.enterText(find.byType(TextField), 'hello A');
    await tester.tap(find.byIcon(Icons.send));
    await tester.pump();
    expect(transportA.enqueueCalls, 1);

    final transportB = _FlakyTransport();
    final controllerB = await _withDeadLetters(transportB, 0);
    await _pumpChat(tester, controllerB);
    await tester.enterText(find.byType(TextField), 'draft B');

    // A's send fails while B is shown: B's draft and notices are
    // untouched, and the failure is held on A's controller.
    transportA.gate!.complete();
    transportA.gate = null;
    await tester.pumpAndSettle();
    expect(find.text('draft B'), findsOneWidget);
    expect(find.text('Could not send'), findsNothing);
    expect(controllerA.hasSendFailure, isTrue);
    expect(controllerB.hasSendFailure, isFalse);

    // Swap back: unlike an accepted send, the failed text is
    // still the user's draft — restored verbatim, with the
    // failure notice and dead-letter banner, and no stale busy.
    await _pumpChat(tester, controllerA);
    expect(
        tester.widget<TextField>(find.byType(TextField)).controller!.text,
        'hello A',
        reason: 'failed send text must survive as the draft');
    // Exactly two: the standalone failure notice and the banner
    // row label. A duplicated notice on swap-back fails here.
    expect(find.text('Could not send'), findsNWidgets(2));
    expect(find.text('1 message could not be sent'), findsOneWidget);
    expect(transportB.enqueueCalls, 0, reason: 'no send leaked to B');
    final sendButton = tester.widget<IconButton>(
      find.ancestor(
        of: find.byIcon(Icons.send),
        matching: find.byType(IconButton),
      ),
    );
    expect(sendButton.onPressed, isNotNull, reason: 'no stale busy on A');
    expect(transportA.enqueueCalls, 1, reason: 'no duplicate send');

    // B's draft survived the round-trip too.
    await _pumpChat(tester, controllerB);
    expect(find.text('draft B'), findsOneWidget);
    expect(find.text('Could not send'), findsNothing);
    expect(tester.takeException(), isNull);
  });

  testWidgets('draft selection restores verbatim on swap back',
      (tester) async {
    final transportA = _FlakyTransport();
    final controllerA = await _withDeadLetters(transportA, 0);
    await _pumpChat(tester, controllerA);
    await tester.enterText(find.byType(TextField), 'hello A');
    final composeA =
        tester.widget<TextField>(find.byType(TextField)).controller!;
    composeA.selection = const TextSelection(baseOffset: 2, extentOffset: 5);

    final transportB = _FlakyTransport();
    final controllerB = await _withDeadLetters(transportB, 0);
    await _pumpChat(tester, controllerB);
    await tester.enterText(find.byType(TextField), 'draft B');

    await _pumpChat(tester, controllerA);
    final restored =
        tester.widget<TextField>(find.byType(TextField)).controller!;
    expect(restored.text, 'hello A');
    expect(restored.selection,
        const TextSelection(baseOffset: 2, extentOffset: 5),
        reason: 'selection, not just text, is part of the draft');
    expect(tester.takeException(), isNull);
  });

  testWidgets('RTL draft selection restores verbatim, composing commits on swap',
      (tester) async {
    final transportA = _FlakyTransport();
    final controllerA = await _withDeadLetters(transportA, 0);
    await _pumpChat(tester, controllerA, locale: const Locale('ar'));
    expect(
      Directionality.of(tester.element(find.byType(ChatScreen))),
      TextDirection.rtl,
    );
    await tester.enterText(find.byType(TextField), 'مرحبا بالعالم');
    final composeA =
        tester.widget<TextField>(find.byType(TextField)).controller!;
    // Logical offsets in RTL text: a backwards selection (base
    // after extent) with upstream affinity, over the composing
    // region an IME would still be holding.
    const draftValue = TextEditingValue(
      text: 'مرحبا بالعالم',
      selection: TextSelection(
        baseOffset: 8,
        extentOffset: 3,
        affinity: TextAffinity.upstream,
      ),
      composing: TextRange(start: 3, end: 8),
    );
    composeA.value = draftValue;
    await tester.pump();
    expect(composeA.value, draftValue);

    final transportB = _FlakyTransport();
    final controllerB = await _withDeadLetters(transportB, 0);
    await _pumpChat(tester, controllerB, locale: const Locale('ar'));
    await tester.enterText(find.byType(TextField), 'مسودة أخرى');

    await _pumpChat(tester, controllerA, locale: const Locale('ar'));
    final restored =
        tester.widget<TextField>(find.byType(TextField)).controller!;
    expect(restored.value, draftValue.copyWith(composing: TextRange.empty),
        reason: 'RTL text, backwards selection and affinity restore '
            'verbatim; the composing region commits at swap-away '
            'instead of resurrecting into a new IME session');

    // Mixed-direction draft: Arabic, a Latin word and digits,
    // selection spanning the direction boundary.
    const mixedValue = TextEditingValue(
      text: 'اجتماع Majlis الساعة 5',
      selection: TextSelection(
        baseOffset: 7,
        extentOffset: 20,
        affinity: TextAffinity.downstream,
      ),
      composing: TextRange(start: 14, end: 20),
    );
    restored.value = mixedValue;
    await tester.pump();
    expect(restored.value, mixedValue);

    await _pumpChat(tester, controllerB, locale: const Locale('ar'));
    expect(
        tester.widget<TextField>(find.byType(TextField)).controller!.value,
        const TextEditingValue(
          text: 'مسودة أخرى',
          selection: TextSelection.collapsed(offset: 10),
        ),
        reason: 'B draft value untouched by A mixed-direction draft');

    await _pumpChat(tester, controllerA, locale: const Locale('ar'));
    expect(
        tester.widget<TextField>(find.byType(TextField)).controller!.value,
        mixedValue.copyWith(composing: TextRange.empty),
        reason: 'mixed-direction selection restores verbatim, not '
            're-derived from the text, and its composing region '
            'commits at swap-away');
    expect(tester.takeException(), isNull);
  });

  testWidgets('swap away and back during busy retry restores the flight',
      (tester) async {
    final transportA = _FlakyTransport();
    final controllerA = await _withDeadLetters(transportA, 2);
    await _pumpChat(tester, controllerA);
    transportA.gate = Completer<void>();
    // Keyboard-activate the first Retry so focus restoration
    // across the round-trip is pinned too.
    var focusedRetry = false;
    for (var i = 0; i < 16 && !focusedRetry; i++) {
      await tester.sendKeyEvent(LogicalKeyboardKey.tab);
      await tester.pump();
      final ctx = FocusManager.instance.primaryFocus?.context;
      final button = ctx?.findAncestorWidgetOfExactType<TextButton>();
      final label = button?.child;
      focusedRetry = label is Text && label.data == 'Retry';
    }
    expect(focusedRetry, isTrue, reason: 'Retry not tab-focusable');
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pump();
    expect(find.text('Waiting'), findsOneWidget);
    // Identity: the gated flight is env-ui-1's retry attempt.
    expect(transportA.enqueueKeys, ['env-ui-1', 'env-ui-2', 'env-ui-1']);

    final transportB = _FlakyTransport();
    final controllerB = await _withDeadLetters(transportB, 1);
    await _pumpChat(tester, controllerB);
    expect(find.text('1 message could not be sent'), findsOneWidget);
    expect(find.text('Waiting'), findsNothing);

    // Swap back while A's flight is still gated: the flight is
    // A's again — frozen 2-row snapshot, Waiting row, busy
    // actions — not a live 1-row banner with the retrying
    // envelope vanished and a second flight startable.
    await _pumpChat(tester, controllerA);
    expect(find.text('2 messages could not be sent'), findsOneWidget);
    expect(find.text('Waiting'), findsOneWidget);
    final retryButton = tester.widget<TextButton>(
      find.widgetWithText(TextButton, 'Retry'),
    );
    expect(retryButton.onPressed, isNull, reason: 'busy restored on A');

    // The restored flight lands as a failure on A; B untouched.
    transportA.gate!.complete();
    transportA.gate = null;
    await tester.pumpAndSettle();
    expect(controllerA.hasRetryFailure, isTrue);
    expect(controllerB.hasRetryFailure, isFalse);
    expect(find.text('Still could not send'), findsOneWidget);
    expect(find.text('2 messages could not be sent'), findsOneWidget);
    expect(find.text('Waiting'), findsNothing);
    // Focus restored to env-ui-1's Retry (renumbered second
    // row): Enter retries env-ui-1 again, not the first row.
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(transportA.enqueueKeys.last, 'env-ui-1');

    await _pumpChat(tester, controllerB);
    expect(find.text('Still could not send'), findsNothing);
    expect(find.text('1 message could not be sent'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('retry failure landing during B surfaces on swap back',
      (tester) async {
    final transportA = _FlakyTransport();
    final controllerA = await _withDeadLetters(transportA, 2);
    await _pumpChat(tester, controllerA);
    transportA.gate = Completer<void>();
    await tester.tap(find.text('Retry').first);
    await tester.pump();
    expect(transportA.enqueueKeys.last, 'env-ui-1');

    final transportB = _FlakyTransport();
    final controllerB = await _withDeadLetters(transportB, 1);
    await _pumpChat(tester, controllerB);

    // A's flight fails while B is shown: nothing of A leaks.
    transportA.gate!.complete();
    transportA.gate = null;
    await tester.pumpAndSettle();
    expect(controllerA.hasRetryFailure, isTrue);
    expect(controllerB.hasRetryFailure, isFalse);
    expect(find.text('Still could not send'), findsNothing);
    expect(find.text('1 message could not be sent'), findsOneWidget);

    // Swap back: held truth re-seeds, no stale busy/snapshot.
    await _pumpChat(tester, controllerA);
    expect(find.text('Still could not send'), findsOneWidget);
    expect(find.text('2 messages could not be sent'), findsOneWidget);
    expect(find.text('Waiting'), findsNothing);
    final retryButton = tester.widget<TextButton>(
      find.widgetWithText(TextButton, 'Retry').first,
    );
    expect(retryButton.onPressed, isNotNull, reason: 'no stale busy on A');
    expect(tester.takeException(), isNull);
  });

  testWidgets('no-op retry notice survives swap away and back',
      (tester) async {
    final transportA = _FlakyTransport();
    final controllerA = await _withDeadLetters(transportA, 1);
    await _pumpChat(tester, controllerA);
    final callsBefore = transportA.enqueueCalls;

    // The letter resolves outside this screen after the banner
    // rendered; tapping the stale Retry row is a no-op: nothing
    // reaches the transport and the controller records nothing,
    // so the notice is screen-local only.
    expect(await controllerA.abandonDeadLetter('env-ui-1'), isTrue);
    await tester.tap(find.widgetWithText(TextButton, 'Retry'));
    await tester.pumpAndSettle();
    expect(transportA.enqueueCalls, callsBefore,
        reason: 'no-op retry attempted nothing');
    expect(controllerA.hasRetryFailure, isFalse);
    expect(find.text('Still could not send'), findsOneWidget);
    expect(find.text('1 message could not be sent'), findsNothing);

    final transportB = _FlakyTransport();
    final controllerB = await _withDeadLetters(transportB, 0);
    await _pumpChat(tester, controllerB);
    expect(find.text('Still could not send'), findsNothing);

    // Swap back: the local notice is A's and must not be lost
    // to the re-seed (or to the swap-back refresh poll, which
    // resolves nothing about the attempt).
    await _pumpChat(tester, controllerA);
    expect(find.text('Still could not send'), findsOneWidget);
    await tester.tap(find.byIcon(Icons.refresh));
    await tester.pumpAndSettle();
    expect(find.text('Still could not send'), findsOneWidget);

    // A resolving outcome clears it for good.
    transportA.accepting = true;
    await tester.enterText(find.byType(TextField), 'fresh');
    await tester.tap(find.byIcon(Icons.send));
    await tester.pumpAndSettle();
    expect(find.text('Still could not send'), findsNothing);
    await _pumpChat(tester, controllerB);
    await _pumpChat(tester, controllerA);
    expect(find.text('Still could not send'), findsNothing);
    expect(tester.takeException(), isNull);
  });

  testWidgets('no-op retry landing during B surfaces on swap back',
      (tester) async {
    final transportA = _FlakyTransport();
    final controllerA =
        await _withDeadLetters(transportA, 1, gatedRetry: true)
            as _GatedRetryController;
    await _pumpChat(tester, controllerA);
    final callsBefore = transportA.enqueueCalls;

    // The letter resolves outside this screen, then the stale
    // Retry row is tapped: the retry is a no-op (nothing reaches
    // the transport, the controller records nothing), but its
    // outcome is held in flight so it lands after the swap —
    // the screen must record the local-only notice for A before
    // checking which conversation is bound, or it vanishes.
    expect(await controllerA.abandonDeadLetter('env-ui-1'), isTrue);
    controllerA.retryGate = Completer<void>();
    await tester.tap(find.widgetWithText(TextButton, 'Retry'));
    await tester.pump();
    // Snapshot is empty (letter already gone), so no Waiting
    // row; busy shows on Refresh instead.
    expect(find.text('1 message could not be sent'), findsNothing);
    final refreshA = tester.widget<IconButton>(
      find.widgetWithIcon(IconButton, Icons.refresh),
    );
    expect(refreshA.onPressed, isNull, reason: 'A flight in the air');
    expect(transportA.enqueueCalls, callsBefore);

    // B is shown with its own retry flight in the air, so A's
    // landing must neither leak its notice over B nor clear
    // B's busy state.
    final transportB = _FlakyTransport();
    final controllerB = await _withDeadLetters(transportB, 1);
    await _pumpChat(tester, controllerB);
    transportB.gate = Completer<void>();
    await tester.tap(find.widgetWithText(TextButton, 'Retry'));
    await tester.pump();
    expect(find.text('Waiting'), findsOneWidget);

    controllerA.retryGate!.complete();
    controllerA.retryGate = null;
    await tester.pump();
    await tester.pump();
    expect(controllerA.hasRetryFailure, isFalse,
        reason: 'no-op recorded nothing held');
    expect(transportA.enqueueCalls, callsBefore,
        reason: 'no-op retry attempted nothing');
    expect(find.text('Still could not send'), findsNothing,
        reason: 'A notice must not leak over B');
    expect(find.text('Waiting'), findsOneWidget,
        reason: 'B flight still owns busy');
    final discardB = tester.widget<TextButton>(
      find.widgetWithText(TextButton, 'Discard'),
    );
    expect(discardB.onPressed, isNull, reason: 'B busy not cleared by A');

    // B's own flight lands as a held failure on B.
    transportB.gate!.complete();
    transportB.gate = null;
    await tester.pumpAndSettle();
    expect(controllerB.hasRetryFailure, isTrue);
    expect(find.text('Still could not send'), findsOneWidget);

    // Swap back: A's local no-op notice surfaces there, with no
    // stale busy/snapshot resurrected from the settled flight,
    // and the swap-back refresh poll does not eat it.
    await _pumpChat(tester, controllerA);
    expect(find.text('Still could not send'), findsOneWidget);
    expect(find.text('Waiting'), findsNothing);
    expect(find.text('1 message could not be sent'), findsNothing);
    final refresh = tester.widget<IconButton>(
      find.widgetWithIcon(IconButton, Icons.refresh),
    );
    expect(refresh.onPressed, isNotNull, reason: 'no stale busy on A');
    await tester.tap(find.byIcon(Icons.refresh));
    await tester.pumpAndSettle();
    expect(find.text('Still could not send'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('no-op discard landing during B surfaces on swap back',
      (tester) async {
    final transportA = _FlakyTransport();
    final controllerA = await _withDeadLetters(transportA, 1);
    await _pumpChat(tester, controllerA);
    await tester.tap(find.widgetWithText(TextButton, 'Discard'));
    await tester.pumpAndSettle();
    expect(find.byType(AlertDialog), findsOneWidget);

    // The letter resolves outside this screen while the dialog
    // is up, then the screen swaps to B under the open dialog.
    expect(await controllerA.abandonDeadLetter('env-ui-1'), isTrue);
    final transportB = _FlakyTransport();
    final controllerB = await _withDeadLetters(transportB, 0);
    await _pumpChat(tester, controllerB);
    expect(find.byType(AlertDialog), findsOneWidget);

    // Confirming now discards nothing on A (no-op, records
    // nothing held) and must not raise A's notice over B.
    await tester.tap(
      find.descendant(
        of: find.byType(AlertDialog),
        matching: find.widgetWithText(TextButton, 'Discard'),
      ),
    );
    await tester.pumpAndSettle();
    expect(controllerA.hasAbandonFailure, isFalse);
    expect(controllerB.hasAbandonFailure, isFalse);
    expect(find.text('Could not discard. Try again.'), findsNothing);

    // Swap back: A's local discard notice surfaces there.
    await _pumpChat(tester, controllerA);
    expect(find.text('Could not discard. Try again.'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('controller swap lands banner focus on Refresh',
      (tester) async {
    final transportA = _FlakyTransport();
    final controllerA = await _withDeadLetters(transportA, 1);
    await _pumpChat(tester, controllerA);
    var focusedRetry = false;
    for (var i = 0; i < 16 && !focusedRetry; i++) {
      await tester.sendKeyEvent(LogicalKeyboardKey.tab);
      await tester.pump();
      final ctx = FocusManager.instance.primaryFocus?.context;
      final button = ctx?.findAncestorWidgetOfExactType<TextButton>();
      final label = button?.child;
      focusedRetry = label is Text && label.data == 'Retry';
    }
    expect(focusedRetry, isTrue, reason: 'Retry not tab-focusable');

    // The old conversation's focus nodes are disposed at the
    // swap; keyboard focus must land on a safe operable target
    // (Refresh, never compose or a destructive action), not
    // vanish to the scope.
    final transportB = _FlakyTransport();
    final controllerB = await _withDeadLetters(transportB, 1);
    await _pumpChat(tester, controllerB);
    final ctx = FocusManager.instance.primaryFocus?.context;
    final landed = ctx?.findAncestorWidgetOfExactType<IconButton>();
    expect(landed, isNotNull, reason: 'focus lost at controller swap');
    expect((landed!.icon as Icon).icon, Icons.refresh);
    expect(ctx?.findAncestorWidgetOfExactType<TextField>(), isNull);
    expect(tester.takeException(), isNull);
  });

  testWidgets('retry snapshot labels follow locale and Pro mode changes',
      (tester) async {
    // The frozen banner snapshot exists because the retrying
    // envelope is pending (its live failure lookup is null), but
    // freezing the RENDERED label would strand it in the locale
    // and Simple/Pro mode from tap time: switching language or
    // mode mid-retry must re-render the same captured failure.
    final transport = _FlakyTransport()..permanent = true;
    final controller = await _withDeadLetters(transport, 2);
    await _pumpChat(tester, controller);
    transport
      ..accepting = true
      ..gate = Completer<void>();
    await tester.tap(find.widgetWithText(TextButton, 'Retry').first);
    await tester.pump();
    expect(find.textContaining('cannot be sent as it is'), findsNWidgets(2));

    // Locale switch mid-flight: labels and Waiting follow.
    await _pumpChat(tester, controller,
        locale: const Locale('ar'), settle: false);
    await tester.pump();
    expect(find.textContaining('لا يمكن إرسال هذه الرسالة'), findsNWidgets(2));
    expect(find.textContaining('cannot be sent as it is'), findsNothing);
    expect(find.widgetWithText(TextButton, 'في الانتظار'), findsOneWidget);

    // Pro switch mid-flight: envelope id + refusal code replace
    // the Simple explanation, including for the retrying row
    // whose live failure lookup is null while pending.
    await _pumpChat(tester, controller,
        locale: const Locale('ar'), proMode: true, settle: false);
    await tester.pump();
    expect(find.text('env-ui-1 · PAYLOAD_TOO_LARGE'), findsOneWidget);
    expect(find.text('env-ui-2 · PAYLOAD_TOO_LARGE'), findsOneWidget);
    expect(find.textContaining('لا يمكن إرسال هذه الرسالة'), findsNothing);

    // Back to Simple English: the captured failure renders again.
    await _pumpChat(tester, controller, settle: false);
    await tester.pump();
    expect(find.textContaining('cannot be sent as it is'), findsNWidgets(2));
    expect(find.text('env-ui-1 · PAYLOAD_TOO_LARGE'), findsNothing);

    transport.gate!.complete();
    transport.gate = null;
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-2']);
    expect(find.text('1 message could not be sent'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('swap and locale switch mid-retry re-render stashed snapshot',
      (tester) async {
    // Combo of the two pins above: A's gated retry snapshot is
    // stashed at swap-away, B renders in Arabic, and A returns
    // in Arabic Pro. The stashed failure DATA must re-render in
    // the new locale/mode — not strand English Simple labels,
    // not leak onto B, and not lose the busy Waiting row.
    final transportA = _FlakyTransport()..permanent = true;
    final controllerA = await _withDeadLetters(transportA, 2);
    await _pumpChat(tester, controllerA);
    transportA
      ..accepting = true
      ..gate = Completer<void>();
    await tester.tap(find.widgetWithText(TextButton, 'Retry').first);
    await tester.pump();
    expect(find.textContaining('cannot be sent as it is'), findsNWidgets(2));
    expect(find.widgetWithText(TextButton, 'Waiting'), findsOneWidget);

    final transportB = _FlakyTransport();
    final controllerB = await _withDeadLetters(transportB, 1);
    await _pumpChat(tester, controllerB,
        locale: const Locale('ar'), settle: false);
    await tester.pump();
    // B is generic (not permanent) and carries none of A's rows.
    expect(find.text('رسالة واحدة تعذر إرسالها'), findsOneWidget);
    expect(find.textContaining('لا يمكن إرسال هذه الرسالة'), findsNothing);
    expect(find.textContaining('cannot be sent as it is'), findsNothing);
    expect(find.widgetWithText(TextButton, 'في الانتظار'), findsNothing);
    expect(transportB.enqueueKeys, ['env-ui-1']);

    // A returns in Arabic Pro while its flight is still gated:
    // captured failures render as id + code, Waiting in Arabic.
    await _pumpChat(tester, controllerA,
        locale: const Locale('ar'), proMode: true, settle: false);
    await tester.pump();
    expect(find.text('env-ui-1 · PAYLOAD_TOO_LARGE'), findsOneWidget);
    expect(find.text('env-ui-2 · PAYLOAD_TOO_LARGE'), findsOneWidget);
    expect(find.widgetWithText(TextButton, 'في الانتظار'), findsOneWidget);
    expect(find.textContaining('cannot be sent as it is'), findsNothing);

    // Back to English Simple, still gated: same captured data.
    await _pumpChat(tester, controllerA, settle: false);
    await tester.pump();
    expect(find.textContaining('cannot be sent as it is'), findsNWidgets(2));
    expect(find.widgetWithText(TextButton, 'Waiting'), findsOneWidget);

    transportA.gate!.complete();
    transportA.gate = null;
    await tester.pumpAndSettle();
    expect(controllerA.deadLetterIds, ['env-ui-2']);
    expect(controllerB.deadLetterIds, ['env-ui-1']);
    expect(find.text('1 message could not be sent'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets(
      'null failure after restart stays generic across locale and Pro',
      (tester) async {
    // Dead-lettered before a restart: the journal replays the
    // letters, but the refusal reason was in-memory only, so
    // deadLetterFailure is honestly null. The frozen snapshot
    // captures that null; locale/Pro switches mid-retry must
    // re-render the generic text in the new language and, in
    // Pro, the bare envelope id — never an invented code and
    // never a permanence claim for the unknown bucket. A
    // snapshot lookup that fell through to the live failure
    // would also stay null here, so the pin that bites is the
    // rendered text at every switch.
    final transport = _FlakyTransport()..permanent = true;
    final lines = <String>[];
    final identity = DeviceIdentity.generate();
    var next = 0;
    ChatController restarted() => ChatController(
          transport: transport,
          identity: identity,
          peerPublicKeyB64: identity.publicKeyB64,
          myQueue: 'me',
          peerQueue: 'peer',
          outbox: DurableOutbox((
            read: () => List.of(lines),
            append: (line) async => lines.add(line),
          ), maxAttempts: 1),
          idGenerator: () => 'env-ui-${++next}',
        );
    final before = restarted();
    await expectLater(before.send('msg 0'), throwsStateError);
    await expectLater(before.send('msg 1'), throwsStateError);
    expect(before.deadLetterFailure('env-ui-1'), isNotNull);

    final controller = restarted();
    expect(controller.deadLetterIds, ['env-ui-1', 'env-ui-2']);
    expect(controller.deadLetterFailure('env-ui-1'), isNull);
    expect(controller.deadLetterFailure('env-ui-2'), isNull);

    await _pumpChat(tester, controller);
    expect(find.text('Could not send'), findsNWidgets(2));
    expect(find.textContaining('cannot be sent as it is'), findsNothing);

    transport
      ..accepting = true
      ..gate = Completer<void>();
    await tester.tap(find.widgetWithText(TextButton, 'Retry').first);
    await tester.pump();
    expect(find.text('Could not send'), findsNWidgets(2));
    expect(find.widgetWithText(TextButton, 'Waiting'), findsOneWidget);

    // Locale switch mid-flight: generic text follows, still no
    // permanent explanation for the unknown reason.
    await _pumpChat(tester, controller,
        locale: const Locale('ar'), settle: false);
    await tester.pump();
    expect(find.text('تعذر الإرسال'), findsNWidgets(2));
    expect(find.text('Could not send'), findsNothing);
    expect(find.textContaining('لا يمكن إرسال هذه الرسالة'), findsNothing);
    expect(find.widgetWithText(TextButton, 'في الانتظار'), findsOneWidget);

    // Pro switch mid-flight: bare ids only — no code, no
    // separator, nothing invented for either row.
    await _pumpChat(tester, controller,
        locale: const Locale('ar'), proMode: true, settle: false);
    await tester.pump();
    expect(find.text('env-ui-1'), findsOneWidget);
    expect(find.text('env-ui-2'), findsOneWidget);
    expect(find.textContaining('·'), findsNothing);
    expect(find.textContaining('PAYLOAD_TOO_LARGE'), findsNothing);
    expect(find.text('تعذر الإرسال'), findsNothing);

    // Back to Simple English: the generic text renders again.
    await _pumpChat(tester, controller, settle: false);
    await tester.pump();
    expect(find.text('Could not send'), findsNWidgets(2));
    expect(find.text('env-ui-1'), findsNothing);

    transport.gate!.complete();
    transport.gate = null;
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-2']);
    expect(find.text('1 message could not be sent'), findsOneWidget);
    expect(find.text('Could not send'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('Pro label carries refusal status across locale switch',
      (tester) async {
    // The status suffix is part of the captured failure data,
    // so it must survive the snapshot re-render exactly like
    // the code — and stay out of Simple mode in both locales.
    final transport = _FlakyTransport()
      ..permanent = true
      ..statusCode = 413;
    final controller = await _withDeadLetters(transport, 2);
    await _pumpChat(tester, controller, proMode: true);
    expect(find.text('env-ui-1 · PAYLOAD_TOO_LARGE 413'), findsOneWidget);
    expect(find.text('env-ui-2 · PAYLOAD_TOO_LARGE 413'), findsOneWidget);

    transport
      ..accepting = true
      ..gate = Completer<void>();
    await tester.tap(find.widgetWithText(TextButton, 'Retry').first);
    await tester.pump();
    expect(find.text('env-ui-1 · PAYLOAD_TOO_LARGE 413'), findsOneWidget);

    await _pumpChat(tester, controller,
        locale: const Locale('ar'), proMode: true, settle: false);
    await tester.pump();
    expect(find.text('env-ui-1 · PAYLOAD_TOO_LARGE 413'), findsOneWidget);
    expect(find.text('env-ui-2 · PAYLOAD_TOO_LARGE 413'), findsOneWidget);

    await _pumpChat(tester, controller,
        locale: const Locale('ar'), settle: false);
    await tester.pump();
    expect(find.textContaining('لا يمكن إرسال هذه الرسالة'), findsNWidgets(2));
    expect(find.textContaining('413'), findsNothing);
    expect(find.textContaining('PAYLOAD_TOO_LARGE'), findsNothing);

    transport.gate!.complete();
    transport.gate = null;
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-2']);
    expect(tester.takeException(), isNull);
  });

  // Narrow width / large text: the dead-letter row overflowed
  // horizontally (139px at 320dp 2x English, 67px at 280dp 1x
  // Arabic) and the body column overflowed vertically (654px
  // at 320dp 2x Arabic Pro), pushing compose off-screen. The
  // actions now wrap inside flexible buttons and the header
  // block scrolls; compose stays on-screen and Retry stays
  // tappable at every measured combination.
  for (final (width, scale, locale, pro, retryLabel) in [
    (320.0, 2.0, const Locale('en'), false, 'Retry'),
    (320.0, 2.0, const Locale('ar'), true, 'إعادة المحاولة'),
    (280.0, 1.0, const Locale('ar'), false, 'إعادة المحاولة'),
    (240.0, 1.0, const Locale('en'), false, 'Retry'),
  ]) {
    testWidgets(
        'narrow ${width}dp ${scale}x ${locale.languageCode} pro=$pro '
        'no overflow, compose on-screen, retry tappable', (tester) async {
      final transport = _FlakyTransport();
      final controller = await _withDeadLetters(transport, 2);
      await _pumpChat(
        tester,
        controller,
        locale: locale,
        proMode: pro,
        size: Size(width, 640),
        textScale: scale,
      );
      expect(tester.takeException(), isNull);
      expect(find.widgetWithText(TextButton, retryLabel), findsNWidgets(2));

      // Compose send button fully inside the surface.
      final sendRect = tester.getRect(find.byIcon(Icons.send));
      expect(sendRect.left, greaterThanOrEqualTo(0));
      expect(sendRect.right, lessThanOrEqualTo(width));
      expect(sendRect.bottom, lessThanOrEqualTo(640));

      // Retry is reachable (scrolling the header/banner as
      // needed) and actually retries that letter.
      transport.accepting = true;
      final firstRetry = find.widgetWithText(TextButton, retryLabel).first;
      await tester.ensureVisible(firstRetry);
      await tester.pumpAndSettle();
      await tester.tap(firstRetry);
      await tester.pumpAndSettle();
      expect(controller.deadLetterIds, ['env-ui-2']);
      expect(tester.takeException(), isNull);
    });
  }

  // Normal-size regression guard for the header height cap: a
  // loose Flexible header reserved its flex share up front and
  // left blank space below compose (send button measured
  // floating at y=501 of 640 with no dead letters, header
  // viewport capped so Retry was partly off-viewport with 2).
  // The non-flex cap must leave normal layout untouched:
  // compose bottom-anchored, banner actions fully visible and
  // directly tappable without scrolling.
  testWidgets('normal 360x640 no dead letters: compose bottom-anchored',
      (tester) async {
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 0);
    await _pumpChat(tester, controller, size: const Size(360, 640));
    expect(tester.takeException(), isNull);
    final sendRect = tester.getRect(find.byIcon(Icons.send));
    expect(sendRect.bottom, greaterThan(600));
    expect(sendRect.bottom, lessThanOrEqualTo(640));
  });

  testWidgets('normal 360x640 two dead letters: retry visible, direct tap',
      (tester) async {
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 2);
    await _pumpChat(tester, controller, size: const Size(360, 640));
    expect(tester.takeException(), isNull);
    final firstRetry = find.widgetWithText(TextButton, 'Retry').first;
    final retryRect = tester.getRect(firstRetry);
    expect(retryRect.top, greaterThanOrEqualTo(0));
    expect(retryRect.bottom, lessThanOrEqualTo(640));
    // No ensureVisible: at normal size nothing needs scrolling,
    // so the tap must land as-is.
    transport.accepting = true;
    await tester.tap(firstRetry);
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-2']);
    expect(tester.takeException(), isNull);
  });

  // Header-cap refinement: the old 2/3-of-body cap clipped the
  // second dead-letter row at normal 360x640 (header viewport
  // ended at y=445.3, second row ended at y=492.4) even though
  // the message list could shrink. The cap is now body minus a
  // compose reserve minus a minimum list height, so both rows
  // are fully visible, the empty-list area keeps its minimum,
  // and compose stays bottom-anchored.
  testWidgets(
      'normal 360x640 two dead letters: second row fully visible, '
      'minimum list kept', (tester) async {
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 2);
    await _pumpChat(tester, controller, size: const Size(360, 640));
    expect(tester.takeException(), isNull);

    final headerRect =
        tester.getRect(find.byType(SingleChildScrollView).first);
    final secondRetry = find.widgetWithText(TextButton, 'Retry').last;
    final secondDiscard = find.widgetWithText(TextButton, 'Discard').last;
    expect(tester.getRect(secondRetry).bottom,
        lessThanOrEqualTo(headerRect.bottom));
    expect(tester.getRect(secondDiscard).bottom,
        lessThanOrEqualTo(headerRect.bottom));

    // Minimum list height survives below the header: the empty
    // message sits between header and compose, not squeezed out.
    final emptyRect =
        tester.getRect(find.text('No messages yet — write the first one'));
    expect(emptyRect.top, greaterThanOrEqualTo(headerRect.bottom));
    final sendRect = tester.getRect(find.byIcon(Icons.send));
    expect(emptyRect.bottom, lessThanOrEqualTo(sendRect.top));
    // List height: header bottom to compose top (send icon top
    // minus 16 button padding minus 8 compose top padding).
    expect((sendRect.top - 24) - headerRect.bottom,
        greaterThanOrEqualTo(64 - 0.01));
    expect(sendRect.bottom, greaterThan(600));
    expect(sendRect.bottom, lessThanOrEqualTo(640));

    // No ensureVisible: the second row must be directly tappable.
    transport.accepting = true;
    await tester.tap(secondRetry);
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-1']);
    expect(tester.takeException(), isNull);
  });

  // Bottom safe-area inset (gesture/nav bar): the compose
  // reserve in the header cap includes MediaQuery padding
  // bottom and SafeArea lifts compose by the same inset, so
  // compose must sit fully above the inset, the list keeps
  // its 64dp minimum, and the header shrinks instead of
  // overflowing. This was inspection-only before this pin.
  testWidgets(
      'bottom inset 34dp 360x640 two dead letters: compose above '
      'inset, minimum list kept, second row scroll-reachable', (tester) async {
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 2);
    await _pumpChat(tester, controller,
        size: const Size(360, 640), bottomInset: 34);
    expect(tester.takeException(), isNull);
    const insetTop = 640.0 - 34;
    final sendRect = tester.getRect(find.byIcon(Icons.send));
    final fieldRect = tester.getRect(find.byType(TextField));
    expect(sendRect.bottom, lessThanOrEqualTo(insetTop));
    expect(fieldRect.bottom, lessThanOrEqualTo(insetTop));
    // Anchored to the inset, not floating far above it.
    expect(sendRect.bottom, greaterThan(insetTop - 40));
    final headerRect =
        tester.getRect(find.byType(SingleChildScrollView).first);
    // Measured: header intrinsic height exceeds the cap by
    // ~30dp at this inset, so the second row starts clipped
    // (row bottom y=492.4, header bottom y=462) while the
    // list keeps its minimum; scrolling must reveal it.
    final secondRetry = find.widgetWithText(TextButton, 'Retry').last;
    expect((sendRect.top - 24) - headerRect.bottom,
        greaterThanOrEqualTo(64 - 0.01));
    await tester.ensureVisible(secondRetry);
    await tester.pumpAndSettle();
    final retryRect = tester.getRect(secondRetry);
    expect(retryRect.center.dy, greaterThan(headerRect.top));
    expect(retryRect.center.dy, lessThan(headerRect.bottom));
    transport.accepting = true;
    await tester.tap(secondRetry);
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-1']);
    expect(tester.takeException(), isNull);
  });

  testWidgets(
      'bottom inset 80dp 360x640 two dead letters: header cap '
      'shrinks, list minimum, retry scroll-reachable', (tester) async {
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 2);
    await _pumpChat(tester, controller,
        size: const Size(360, 640), bottomInset: 80);
    expect(tester.takeException(), isNull);
    const insetTop = 640.0 - 80;
    final sendRect = tester.getRect(find.byIcon(Icons.send));
    expect(sendRect.bottom, lessThanOrEqualTo(insetTop));
    expect(sendRect.bottom, greaterThan(insetTop - 40));
    final headerRect =
        tester.getRect(find.byType(SingleChildScrollView).first);
    expect(headerRect.bottom, lessThanOrEqualTo(insetTop));
    expect((sendRect.top - 24) - headerRect.bottom,
        greaterThanOrEqualTo(64 - 0.01));
    // Header is capped, so Retry may need scrolling; it must
    // still be reachable and the tap must actually retry.
    final firstRetry = find.widgetWithText(TextButton, 'Retry').first;
    await tester.ensureVisible(firstRetry);
    await tester.pumpAndSettle();
    final retryRect = tester.getRect(firstRetry);
    expect(retryRect.center.dy, greaterThan(headerRect.top));
    expect(retryRect.center.dy, lessThan(headerRect.bottom));
    transport.accepting = true;
    await tester.tap(firstRetry);
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-2']);
    expect(tester.takeException(), isNull);
  });

  // The Pro failed-to-open line wraps at narrow width / large
  // text (German string, 240dp, 2x): a one-line reserve let the
  // column overflow and pushed compose off-screen (measured
  // 26px overflow with real font metrics). The reserve must
  // measure the wrapped text, not assume one line.
  testWidgets(
      'narrow 240dp 2x de pro failed-to-open wraps: compose on-screen',
      (tester) async {
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 2);
    controller.failedToOpen = 3;
    await _pumpChat(
      tester,
      controller,
      locale: const Locale('de'),
      proMode: true,
      size: const Size(240, 640),
      textScale: 2.0,
    );
    expect(tester.takeException(), isNull);
    final sendRect = tester.getRect(find.byIcon(Icons.send));
    expect(sendRect.bottom, lessThanOrEqualTo(640));
    expect(sendRect.left, greaterThanOrEqualTo(0));
    expect(sendRect.right, lessThanOrEqualTo(240));
  });

  // Software keyboard open (viewInsets bottom 300dp): the body
  // shrinks to 640-56-300=284dp at 360x640. Measured before
  // this pin: compose stayed above the keyboard (field bottom
  // y=320, send bottom y=308, keyboard top y=340), the header
  // capped at 140dp and the message list kept exactly its
  // 64dp minimum, with no overflow. Pin that geometry, prove
  // Retry is scroll-reachable and tappable with the keyboard
  // up, prove a typed message actually sends, and prove
  // closing the keyboard restores the bottom-anchored compose.
  testWidgets(
      'keyboard open 360x640 two dead letters: compose above '
      'keyboard, list minimum, retry and send work', (tester) async {
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 2);
    await _pumpChat(tester, controller, size: const Size(360, 640));
    expect(tester.takeException(), isNull);
    expect(tester.getRect(find.byIcon(Icons.send)).bottom,
        greaterThan(600));

    // Keyboard opens while the screen is already up.
    tester.view.viewInsets = const FakeViewPadding(bottom: 300);
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);
    const keyboardTop = 640.0 - 300;
    final fieldRect = tester.getRect(find.byType(TextField));
    final sendRect = tester.getRect(find.byIcon(Icons.send));
    // Compose fully on-screen above the keyboard, anchored to
    // its top (not floating, not clipped behind it).
    expect(fieldRect.left, greaterThanOrEqualTo(0));
    expect(fieldRect.right, lessThanOrEqualTo(360));
    expect(fieldRect.bottom, lessThanOrEqualTo(keyboardTop));
    expect(fieldRect.bottom, greaterThanOrEqualTo(keyboardTop - 24));
    expect(sendRect.left, greaterThanOrEqualTo(0));
    expect(sendRect.right, lessThanOrEqualTo(360));
    expect(sendRect.bottom, lessThanOrEqualTo(keyboardTop));

    // Header capped, message list keeps its 64dp minimum:
    // list spans header bottom to compose top (compose row top
    // is the higher of field top and send-button top, minus
    // the 8dp compose top padding).
    final headerRect =
        tester.getRect(find.byType(SingleChildScrollView).first);
    final composeTop = (fieldRect.top < sendRect.top - 16
            ? fieldRect.top
            : sendRect.top - 16) -
        8;
    expect(composeTop - headerRect.bottom, greaterThanOrEqualTo(64 - 0.01));
    expect(headerRect.bottom, lessThanOrEqualTo(keyboardTop));

    // Retry reachable by scrolling the header, center inside
    // the header viewport, and the tap actually retries.
    transport.accepting = true;
    final firstRetry = find.widgetWithText(TextButton, 'Retry').first;
    await Scrollable.ensureVisible(tester.element(firstRetry),
        alignment: 0.5);
    await tester.pumpAndSettle();
    final retryRect = tester.getRect(firstRetry);
    expect(retryRect.center.dy, greaterThan(headerRect.top));
    expect(retryRect.center.dy, lessThan(headerRect.bottom));
    expect(retryRect.center.dy, lessThan(keyboardTop));
    await tester.tap(firstRetry);
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-2']);
    expect(tester.takeException(), isNull);

    // Typing and sending work with the keyboard still up.
    await tester.enterText(find.byType(TextField), 'hello keyboard');
    await tester.pumpAndSettle();
    await tester.tap(find.byIcon(Icons.send));
    await tester.pumpAndSettle();
    expect(controller.messages.map((m) => m.text),
        ['msg 0', 'hello keyboard']);
    expect(find.widgetWithText(TextField, 'hello keyboard'), findsNothing);
    // The 64dp list viewport shows the first bubble; the new
    // one is a short list scroll away, not lost behind the
    // keyboard.
    await tester.drag(find.byType(ListView), const Offset(0, -120));
    await tester.pumpAndSettle();
    expect(find.text('hello keyboard'), findsOneWidget);
    expect(controller.deadLetterIds, ['env-ui-2']);
    expect(tester.takeException(), isNull);

    // Keyboard closes: compose returns to the screen bottom.
    tester.view.viewInsets = FakeViewPadding.zero;
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);
    final closedSend = tester.getRect(find.byIcon(Icons.send));
    expect(closedSend.bottom, greaterThan(600));
    expect(closedSend.bottom, lessThanOrEqualTo(640));
  });

  // Same keyboard at the hardest measured combination: 320dp,
  // 2x text, Arabic Pro. Measured: no overflow, field bottom
  // y=323 above the y=340 keyboard top, header capped at
  // 100dp, list ~95dp. The dead-letter row is 280dp tall at
  // 2x, taller than the 100dp header viewport, so no scroll
  // position shows the whole row and ensureVisible parks its
  // center on the viewport edge (y=156); what a user actually
  // taps is the visible slice. Pin that the slice inside the
  // header viewport is at least a 48dp tap target and that
  // tapping it retries. (Capping the inner dead-letter scroll
  // at the header cap was measured worse: nested
  // ensureVisible then parked the center at y=196, below the
  // viewport, so the flat 180dp inner cap stays.)
  testWidgets(
      'keyboard open 320dp 2x ar pro two dead letters: compose '
      'above keyboard, retry visible slice tappable', (tester) async {
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 2);
    await _pumpChat(
      tester,
      controller,
      locale: const Locale('ar'),
      proMode: true,
      size: const Size(320, 640),
      textScale: 2.0,
      keyboardInset: 300,
    );
    expect(tester.takeException(), isNull);
    const keyboardTop = 640.0 - 300;
    final fieldRect = tester.getRect(find.byType(TextField));
    final sendRect = tester.getRect(find.byIcon(Icons.send));
    expect(fieldRect.left, greaterThanOrEqualTo(0));
    expect(fieldRect.right, lessThanOrEqualTo(320));
    expect(fieldRect.bottom, lessThanOrEqualTo(keyboardTop));
    expect(fieldRect.bottom, greaterThanOrEqualTo(keyboardTop - 24));
    expect(sendRect.left, greaterThanOrEqualTo(0));
    expect(sendRect.right, lessThanOrEqualTo(320));
    expect(sendRect.bottom, lessThanOrEqualTo(keyboardTop));

    final headerRect =
        tester.getRect(find.byType(SingleChildScrollView).first);
    final composeTop = (fieldRect.top < sendRect.top - 16
            ? fieldRect.top
            : sendRect.top - 16) -
        8;
    expect(composeTop - headerRect.bottom, greaterThanOrEqualTo(64 - 0.01));
    expect(headerRect.bottom, lessThanOrEqualTo(keyboardTop));

    transport.accepting = true;
    final firstRetry =
        find.widgetWithText(TextButton, 'إعادة المحاولة').first;
    await Scrollable.ensureVisible(tester.element(firstRetry),
        alignment: 0.5);
    await tester.pumpAndSettle();
    final retryRect = tester.getRect(firstRetry);
    expect(retryRect.center.dx, greaterThanOrEqualTo(0));
    expect(retryRect.center.dx, lessThanOrEqualTo(320));
    // Visible slice: intersection of the row with the header
    // viewport (and above the keyboard) is a real tap target.
    final sliceTop =
        retryRect.top > headerRect.top ? retryRect.top : headerRect.top;
    final sliceBottom = retryRect.bottom < headerRect.bottom
        ? retryRect.bottom
        : headerRect.bottom;
    expect(sliceBottom - sliceTop, greaterThanOrEqualTo(48));
    expect(sliceBottom, lessThanOrEqualTo(keyboardTop));
    await tester.tapAt(
        Offset(retryRect.center.dx, (sliceTop + sliceBottom) / 2));
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-2']);
    expect(tester.takeException(), isNull);
  });

  // Large text: Retry/Discard squeezed side by side in Flexible
  // buttons wrap their labels into narrow columns. At 1.5x text
  // and up the actions stack full-width under the row label,
  // Retry above Discard, each a wide tap target; at normal text
  // they stay side by side on the label row.
  testWidgets('large text 320dp 2x: dead-letter actions stack '
      'full-width, retry above discard, tappable', (tester) async {
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 2);
    await _pumpChat(
      tester,
      controller,
      size: const Size(320, 640),
      textScale: 2.0,
    );
    expect(tester.takeException(), isNull);
    final retryRect =
        tester.getRect(find.widgetWithText(TextButton, 'Retry').first);
    final discardRect =
        tester.getRect(find.widgetWithText(TextButton, 'Discard').first);
    // Stacked: Discard starts at or below Retry's bottom edge,
    // both spanning most of the banner's inner width (256dp).
    expect(discardRect.top, greaterThanOrEqualTo(retryRect.bottom - 0.01));
    expect(retryRect.width, greaterThanOrEqualTo(200));
    expect(discardRect.width, greaterThanOrEqualTo(200));
    expect(retryRect.height, greaterThanOrEqualTo(48));
    expect(discardRect.height, greaterThanOrEqualTo(48));

    transport.accepting = true;
    final firstRetry = find.widgetWithText(TextButton, 'Retry').first;
    await tester.ensureVisible(firstRetry);
    await tester.pumpAndSettle();
    await tester.tap(firstRetry);
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-2']);
    expect(tester.takeException(), isNull);
  });

  // Same stack under Arabic RTL: direction must not flip the
  // stack order or offset the full-width actions; Retry stays
  // above Discard, both edges aligned, and Retry still acts on
  // the first envelope.
  testWidgets('large text 320dp 2x ar RTL: dead-letter actions '
      'stack full-width, retry above discard, tappable',
      (tester) async {
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 2);
    await _pumpChat(
      tester,
      controller,
      locale: const Locale('ar'),
      size: const Size(320, 640),
      textScale: 2.0,
    );
    expect(tester.takeException(), isNull);
    final retryFinder =
        find.widgetWithText(TextButton, 'إعادة المحاولة').first;
    final discardFinder = find.widgetWithText(TextButton, 'حذف').first;
    expect(
      Directionality.of(tester.element(retryFinder)),
      TextDirection.rtl,
    );
    final retryRect = tester.getRect(retryFinder);
    final discardRect = tester.getRect(discardFinder);
    expect(discardRect.top, greaterThanOrEqualTo(retryRect.bottom - 0.01));
    expect(retryRect.width, greaterThanOrEqualTo(200));
    expect(discardRect.width, greaterThanOrEqualTo(200));
    expect(retryRect.height, greaterThanOrEqualTo(48));
    expect(discardRect.height, greaterThanOrEqualTo(48));
    // Full-width stack: both actions share the same start (right
    // in RTL) and end edges, neither inset by direction.
    expect((retryRect.right - discardRect.right).abs(), lessThan(1));
    expect((retryRect.left - discardRect.left).abs(), lessThan(1));
    expect(retryRect.left, greaterThanOrEqualTo(0));
    expect(retryRect.right, lessThanOrEqualTo(320));

    transport.accepting = true;
    await tester.ensureVisible(retryFinder);
    await tester.pumpAndSettle();
    await tester.tap(retryFinder);
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-2']);
    expect(tester.takeException(), isNull);
  });

  testWidgets('normal text 360dp 1x: dead-letter actions stay '
      'side by side', (tester) async {
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 2);
    await _pumpChat(tester, controller, size: const Size(360, 640));
    expect(tester.takeException(), isNull);
    final retryRect =
        tester.getRect(find.widgetWithText(TextButton, 'Retry').first);
    final discardRect =
        tester.getRect(find.widgetWithText(TextButton, 'Discard').first);
    expect(discardRect.left, greaterThan(retryRect.left));
    expect((discardRect.top - retryRect.top).abs(), lessThan(1));
    expect(controller.deadLetterIds, ['env-ui-1', 'env-ui-2']);
  });

  // Threshold edge: stacking starts at exactly 1.5x text;
  // just below it the actions stay side by side.
  testWidgets('text scale threshold: 1.49x side by side, '
      '1.5x stacks', (tester) async {
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 2);
    await _pumpChat(
      tester,
      controller,
      size: const Size(360, 640),
      textScale: 1.49,
    );
    expect(tester.takeException(), isNull);
    var retryRect =
        tester.getRect(find.widgetWithText(TextButton, 'Retry').first);
    var discardRect =
        tester.getRect(find.widgetWithText(TextButton, 'Discard').first);
    expect(discardRect.left, greaterThan(retryRect.left));
    expect(discardRect.top, lessThan(retryRect.bottom));

    await _pumpChat(
      tester,
      controller,
      size: const Size(360, 640),
      textScale: 1.5,
    );
    expect(tester.takeException(), isNull);
    retryRect =
        tester.getRect(find.widgetWithText(TextButton, 'Retry').first);
    discardRect =
        tester.getRect(find.widgetWithText(TextButton, 'Discard').first);
    expect(discardRect.top, greaterThanOrEqualTo(retryRect.bottom - 0.01));
    expect(retryRect.width, greaterThanOrEqualTo(200));
  });

  // Focus crossing the stacking threshold: a keyboard user
  // focused on Retry 1 at 1.49x (side by side) must keep
  // focus on that same envelope's keyed node when the text
  // scale crosses to 1.5x (stacked) and back — the row
  // changing shape must not drop focus or move it to another
  // letter. Enter at the end proves which envelope the
  // surviving focus activates.
  testWidgets('focus survives text scale crossing 1.5x '
      'threshold both ways on same Retry', (tester) async {
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 2);
    await _pumpChat(
      tester,
      controller,
      size: const Size(360, 640),
      textScale: 1.49,
    );
    expect(tester.takeException(), isNull);

    final retryFinder = find.widgetWithText(TextButton, 'Retry').first;
    final discardFinder =
        find.widgetWithText(TextButton, 'Discard').first;
    // Side by side below the threshold.
    expect(tester.getRect(discardFinder).left,
        greaterThan(tester.getRect(retryFinder).left));
    expect(tester.getRect(discardFinder).top,
        lessThan(tester.getRect(retryFinder).bottom));

    final node = tester.widget<TextButton>(retryFinder).focusNode!;
    node.requestFocus();
    await tester.pump();
    expect(node.hasFocus, isTrue);
    expect(FocusManager.instance.primaryFocus, same(node));

    // Cross up: stacked geometry, same node still focused,
    // and the rebuilt button still carries that node.
    await _pumpChat(
      tester,
      controller,
      size: const Size(360, 640),
      textScale: 1.5,
    );
    expect(tester.takeException(), isNull);
    expect(tester.getRect(discardFinder).top,
        greaterThanOrEqualTo(tester.getRect(retryFinder).bottom - 0.01));
    expect(tester.widget<TextButton>(retryFinder).focusNode, same(node));
    expect(node.hasFocus, isTrue,
        reason: 'focus lost crossing into stacked layout');
    expect(FocusManager.instance.primaryFocus, same(node));

    // Cross back down: side by side again, focus unmoved.
    await _pumpChat(
      tester,
      controller,
      size: const Size(360, 640),
      textScale: 1.49,
    );
    expect(tester.takeException(), isNull);
    expect(tester.getRect(discardFinder).top,
        lessThan(tester.getRect(retryFinder).bottom));
    expect(tester.widget<TextButton>(retryFinder).focusNode, same(node));
    expect(node.hasFocus, isTrue,
        reason: 'focus lost crossing back to side-by-side layout');
    expect(FocusManager.instance.primaryFocus, same(node));

    // Behavioural identity: Enter activates env-ui-1, the
    // envelope whose Retry held focus through both crossings.
    transport.accepting = true;
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(transport.enqueueKeys.last, 'env-ui-1');
    expect(controller.deadLetterIds, ['env-ui-2']);
    expect(tester.takeException(), isNull);
  });

  // Discard twin of the Retry crossing above: focus on
  // Discard 1 at 1.49x must survive crossing to 1.5x
  // (stacked, Discard below Retry) and back on the same
  // keyed node. The destructive action makes identity
  // load-bearing: Enter at the end must open the
  // confirmation dialog for env-ui-1, and confirming must
  // discard that letter only — a focus node swapped or
  // moved positionally across the shape change could put
  // the dialog (and the deletion) on env-ui-2.
  testWidgets('focus survives text scale crossing 1.5x '
      'threshold both ways on same Discard', (tester) async {
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 2);
    await _pumpChat(
      tester,
      controller,
      size: const Size(360, 640),
      textScale: 1.49,
    );
    expect(tester.takeException(), isNull);

    final retryFinder = find.widgetWithText(TextButton, 'Retry').first;
    final discardFinder =
        find.widgetWithText(TextButton, 'Discard').first;
    // Side by side below the threshold.
    expect(tester.getRect(discardFinder).left,
        greaterThan(tester.getRect(retryFinder).left));
    expect(tester.getRect(discardFinder).top,
        lessThan(tester.getRect(retryFinder).bottom));

    final node = tester.widget<TextButton>(discardFinder).focusNode!;
    node.requestFocus();
    await tester.pump();
    expect(node.hasFocus, isTrue);
    expect(FocusManager.instance.primaryFocus, same(node));

    String? focusedButtonText() {
      final ctx = FocusManager.instance.primaryFocus?.context;
      final button = ctx?.findAncestorWidgetOfExactType<TextButton>();
      final label = button?.child;
      return label is Text ? label.data : null;
    }

    // Cross up: stacked geometry (Discard below Retry), same
    // node still focused, rebuilt button carries that node.
    await _pumpChat(
      tester,
      controller,
      size: const Size(360, 640),
      textScale: 1.5,
    );
    expect(tester.takeException(), isNull);
    expect(tester.getRect(discardFinder).top,
        greaterThanOrEqualTo(tester.getRect(retryFinder).bottom - 0.01));
    expect(tester.widget<TextButton>(discardFinder).focusNode, same(node));
    expect(node.hasFocus, isTrue,
        reason: 'Discard focus lost crossing into stacked layout');
    expect(FocusManager.instance.primaryFocus, same(node));

    // Stacked identity, not just stacked focus: Enter while
    // stacked opens the confirmation dialog for this
    // envelope (Cancel focused, nothing discarded), and
    // Escape returns focus to the same Discard node — a
    // stacked-only miswire of onPressed to another letter
    // would break the Cancel autofocus / focus return,
    // which are keyed by envelope id.
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(find.byType(AlertDialog), findsOneWidget);
    expect(focusedButtonText(), 'Cancel',
        reason: 'stacked discard dialog must open focused on Cancel');
    expect(controller.deadLetterIds, ['env-ui-1', 'env-ui-2'],
        reason: 'opening the stacked dialog must discard nothing');
    await tester.sendKeyEvent(LogicalKeyboardKey.escape);
    await tester.pumpAndSettle();
    expect(find.byType(AlertDialog), findsNothing);
    expect(controller.deadLetterIds, ['env-ui-1', 'env-ui-2']);
    expect(node.hasFocus, isTrue,
        reason: 'Escape must return focus to the same stacked Discard');
    expect(FocusManager.instance.primaryFocus, same(node));

    // Cross back down: side by side again, focus unmoved.
    await _pumpChat(
      tester,
      controller,
      size: const Size(360, 640),
      textScale: 1.49,
    );
    expect(tester.takeException(), isNull);
    expect(tester.getRect(discardFinder).top,
        lessThan(tester.getRect(retryFinder).bottom));
    expect(tester.widget<TextButton>(discardFinder).focusNode, same(node));
    expect(node.hasFocus, isTrue,
        reason: 'Discard focus lost crossing back to side-by-side');
    expect(FocusManager.instance.primaryFocus, same(node));

    // Behavioural identity: Enter opens the confirmation
    // dialog (focused on Cancel, never the destructive
    // action); Tab + Enter confirms, and env-ui-1 — the
    // envelope whose Discard held focus through both
    // crossings — is the letter discarded.
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(find.byType(AlertDialog), findsOneWidget);
    expect(focusedButtonText(), 'Cancel',
        reason: 'discard dialog must open focused on Cancel');
    expect(controller.deadLetterIds, ['env-ui-1', 'env-ui-2'],
        reason: 'opening the dialog must discard nothing');
    await tester.sendKeyEvent(LogicalKeyboardKey.tab);
    await tester.pump();
    expect(focusedButtonText(), 'Discard');
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-2'],
        reason: 'confirmed discard must remove env-ui-1 only');
    expect(focusedButtonText(), 'Retry',
        reason: 'focus must land on first remaining Retry after discard');
    expect(tester.takeException(), isNull);
  });

  // Busy stacked state: while a retry is in flight at large
  // text, the retrying row's stacked action reads Waiting and
  // must keep the full-width stack geometry (above its own
  // Discard, wide tap target) instead of collapsing back to
  // the label row, and every stacked action in the banner is
  // disabled until the flight settles. Probe-verified when
  // stacking landed; pinned in-suite here.
  testWidgets('large text 320dp 2x busy: Waiting keeps stack, '
      'all stacked actions disabled', (tester) async {
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 2);
    await _pumpChat(
      tester,
      controller,
      size: const Size(320, 640),
      textScale: 2.0,
    );
    expect(tester.takeException(), isNull);

    // Relay accepts, but slowly: the first retry stays busy.
    final callsBefore = transport.enqueueCalls;
    transport
      ..accepting = true
      ..gate = Completer<void>();
    final firstRetry = find.widgetWithText(TextButton, 'Retry').first;
    await tester.ensureVisible(firstRetry);
    await tester.pumpAndSettle();
    await tester.tap(firstRetry);
    await tester.pump();

    // Only the retrying row says Waiting; the other row still
    // offers Retry, and the banner still counts both letters.
    expect(find.widgetWithText(TextButton, 'Waiting'), findsOneWidget);
    expect(find.widgetWithText(TextButton, 'Retry'), findsOneWidget);
    expect(find.widgetWithText(TextButton, 'Discard'), findsNWidgets(2));
    expect(find.text('2 messages could not be sent'), findsOneWidget);

    // Stack geometry survives busy: Waiting full-width above
    // its Discard, both wide targets, edges aligned.
    final waitingRect =
        tester.getRect(find.widgetWithText(TextButton, 'Waiting'));
    final discardRect =
        tester.getRect(find.widgetWithText(TextButton, 'Discard').first);
    expect(discardRect.top, greaterThanOrEqualTo(waitingRect.bottom - 0.01));
    expect(waitingRect.width, greaterThanOrEqualTo(200));
    expect(discardRect.width, greaterThanOrEqualTo(200));
    expect(waitingRect.height, greaterThanOrEqualTo(48));
    expect(discardRect.height, greaterThanOrEqualTo(48));
    expect((waitingRect.left - discardRect.left).abs(), lessThan(1));
    expect((waitingRect.right - discardRect.right).abs(), lessThan(1));

    // Every banner action disabled while busy, in widget and
    // semantics alike; tapping one starts nothing.
    for (final button in tester.widgetList<TextButton>(
      find.byType(TextButton),
    )) {
      expect(button.onPressed, isNull);
    }
    // Semantics disabled too, checked in the two scroll
    // positions the header slice allows: the second row
    // starts below the viewport (its node hidden until
    // scrolled in), and scrolling it in hides the first row.
    final semantics = tester.ensureSemantics();
    void expectDisabled(String label) {
      expect(
        tester.getSemantics(find.bySemanticsLabel(label)),
        matchesSemantics(
          label: label,
          isButton: true,
          hasEnabledState: true,
          isEnabled: false,
          hasTapAction: false,
        ),
        reason: label,
      );
    }

    expectDisabled('Retry 1');
    expectDisabled('Discard 1');
    expectDisabled('Retry 2');
    await tester.ensureVisible(
        find.widgetWithText(TextButton, 'Discard').last);
    await tester.pump();
    expect(find.widgetWithText(TextButton, 'Waiting'), findsOneWidget);
    expectDisabled('Discard 2');
    semantics.dispose();
    await tester.tap(find.widgetWithText(TextButton, 'Retry'));
    await tester.pump();
    expect(transport.enqueueCalls, callsBefore + 1);

    // Flight settles: first letter accepted, Waiting gone,
    // remaining row's stacked actions re-enable in place.
    transport.gate!.complete();
    transport.gate = null;
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-2']);
    expect(find.widgetWithText(TextButton, 'Waiting'), findsNothing);
    final retryRect =
        tester.getRect(find.widgetWithText(TextButton, 'Retry'));
    final discard2Rect =
        tester.getRect(find.widgetWithText(TextButton, 'Discard'));
    expect(discard2Rect.top, greaterThanOrEqualTo(retryRect.bottom - 0.01));
    expect(retryRect.width, greaterThanOrEqualTo(200));
    for (final button in tester.widgetList<TextButton>(
      find.byType(TextButton),
    )) {
      expect(button.onPressed, isNotNull);
    }
    expect(tester.takeException(), isNull);
  });

  // Very small height: at 360x200 the body is 144dp, exactly
  // the compose reserve (80) plus the minimum list (64), so
  // the raw header cap reaches zero. Measured before the
  // floor: header height 0 and the banner semantics node
  // flagged isHidden — assistive tech could neither hear
  // the count nor reach Retry/Discard, and no visible slice
  // existed to scroll to. The 48dp header floor (active
  // whenever the raw cap is under 48dp, taken from the list
  // minimum) keeps a
  // scrollable slice: the count is a live region once
  // scrolled into view and the numbered actions stay
  // enabled buttons whose semantics tap really retries.
  testWidgets(
      'collapsed header 360x200: banner semantics live, '
      'numbered actions operable', (tester) async {
    final semantics = tester.ensureSemantics();
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 2);
    await _pumpChat(tester, controller, size: const Size(360, 200));
    expect(tester.takeException(), isNull);

    // Header keeps its 48dp floor instead of collapsing to
    // zero; compose keeps its reserve and stays on-screen,
    // the list gives up the difference (64 - 48 = 16dp).
    final headerRect =
        tester.getRect(find.byType(SingleChildScrollView).first);
    expect(headerRect.height, 48);
    final sendRect = tester.getRect(find.byIcon(Icons.send));
    expect(sendRect.bottom, lessThanOrEqualTo(200));
    expect((sendRect.top - 24) - headerRect.bottom,
        greaterThanOrEqualTo(16 - 0.01));

    // Scroll the banner into the header slice: only then are
    // its semantics nodes unhidden for assistive tech.
    await tester.ensureVisible(find.text('2 messages could not be sent'));
    await tester.pumpAndSettle();

    // Count announced, actions numbered, enabled, tappable.
    expect(
      tester.getSemantics(find.text('2 messages could not be sent')),
      matchesSemantics(
        label: '2 messages could not be sent',
        isLiveRegion: true,
      ),
    );
    // First row is in the slice; second row is below it and
    // legitimately hidden until scrolled to (checked below).
    for (final label in ['Retry 1', 'Discard 1']) {
      expect(
        tester.getSemantics(find.bySemanticsLabel(label)),
        matchesSemantics(
          label: label,
          isButton: true,
          hasEnabledState: true,
          isEnabled: true,
          hasTapAction: true,
        ),
        reason: label,
      );
    }

    // Scrolling the second row into the slice unhides it too.
    await tester.ensureVisible(
        find.widgetWithText(TextButton, 'Retry').last);
    await tester.pumpAndSettle();
    for (final label in ['Retry 2', 'Discard 2']) {
      expect(
        tester.getSemantics(find.bySemanticsLabel(label)),
        matchesSemantics(
          label: label,
          isButton: true,
          hasEnabledState: true,
          isEnabled: true,
          hasTapAction: true,
        ),
        reason: label,
      );
    }

    // Semantics tap on Retry 2 retries that envelope.
    transport.accepting = true;
    tester.semantics.tap(find.semantics.byLabel('Retry 2'));
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-1']);
    expect(tester.takeException(), isNull);
    semantics.dispose();
  });

  // Bottom inset + keyboard combo, engine-realistic sequence:
  // gesture-bar inset 34dp present, keyboard opens (the engine
  // consumes the bottom padding into viewInsets, so padding
  // drops to zero while the 300dp keyboard is up), then closes
  // and the inset returns. Each state alone was pinned above;
  // the transitions were not. Measured: inset-only field
  // bottom y=586 (inset top y=606), keyboard-up field bottom
  // y=320 (keyboard top y=340) with header capped y=56..196,
  // closed again byte-identical geometry to inset-only.
  testWidgets(
      'bottom inset 34dp + keyboard open/close 360x640 two dead '
      'letters: compose tracks inset then keyboard then inset',
      (tester) async {
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 2);
    await _pumpChat(tester, controller,
        size: const Size(360, 640), bottomInset: 34);
    expect(tester.takeException(), isNull);
    const insetTop = 640.0 - 34;
    final insetField = tester.getRect(find.byType(TextField));
    final insetSend = tester.getRect(find.byIcon(Icons.send));
    expect(insetField.bottom, lessThanOrEqualTo(insetTop));
    expect(insetSend.bottom, greaterThan(insetTop - 40));

    // Keyboard opens; engine consumes bottom padding.
    tester.view.viewInsets = const FakeViewPadding(bottom: 300);
    tester.view.padding = FakeViewPadding.zero;
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);
    const keyboardTop = 640.0 - 300;
    final kbField = tester.getRect(find.byType(TextField));
    final kbSend = tester.getRect(find.byIcon(Icons.send));
    expect(kbField.bottom, lessThanOrEqualTo(keyboardTop));
    expect(kbField.bottom, greaterThanOrEqualTo(keyboardTop - 24));
    expect(kbSend.bottom, lessThanOrEqualTo(keyboardTop));
    final kbHeader =
        tester.getRect(find.byType(SingleChildScrollView).first);
    final kbComposeTop =
        (kbField.top < kbSend.top - 16 ? kbField.top : kbSend.top - 16) - 8;
    expect(kbComposeTop - kbHeader.bottom, greaterThanOrEqualTo(64 - 0.01));
    expect(kbHeader.bottom, lessThanOrEqualTo(keyboardTop));

    // Retry and send both work in the combo state.
    transport.accepting = true;
    final firstRetry = find.widgetWithText(TextButton, 'Retry').first;
    await Scrollable.ensureVisible(tester.element(firstRetry),
        alignment: 0.5);
    await tester.pumpAndSettle();
    final retryRect = tester.getRect(firstRetry);
    expect(retryRect.center.dy, greaterThan(kbHeader.top));
    expect(retryRect.center.dy, lessThan(kbHeader.bottom));
    await tester.tap(firstRetry);
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-2']);
    await tester.enterText(find.byType(TextField), 'hello combo');
    await tester.pumpAndSettle();
    await tester.tap(find.byIcon(Icons.send));
    await tester.pumpAndSettle();
    expect(controller.messages.map((m) => m.text), ['msg 0', 'hello combo']);
    expect(tester.takeException(), isNull);

    // Keyboard closes; the 34dp inset returns and compose
    // re-anchors to it, not to the raw screen bottom.
    tester.view.viewInsets = FakeViewPadding.zero;
    tester.view.padding = const FakeViewPadding(bottom: 34);
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);
    final closedField = tester.getRect(find.byType(TextField));
    final closedSend = tester.getRect(find.byIcon(Icons.send));
    expect(closedField.bottom, lessThanOrEqualTo(insetTop));
    expect(closedField.bottom, greaterThan(insetTop - 40));
    expect(closedSend.bottom, lessThanOrEqualTo(insetTop));
    expect(closedSend.bottom, greaterThan(insetTop - 40));
    expect(controller.deadLetterIds, ['env-ui-2']);
    // Geometry after close matches the inset-only start.
    expect(closedField, insetField);
    expect(closedSend, insetSend);
  });

  // Both insets reported at once (floating keyboard / OEM nav
  // bar staying below the keyboard): padding 34dp AND
  // viewInsets 300dp. The reserve counts the padding while
  // the Scaffold body already shrank by the keyboard, so the
  // header must give up the extra 34dp (measured header
  // y=56..162 vs y=56..196 padding-free) instead of the list
  // dropping under its 64dp minimum (measured list exactly 64dp) or
  // compose sliding behind the keyboard (field bottom y=286,
  // keyboard top y=340).
  // Exact-geometry pin (double-count guard): inequality-only
  // assertions here were one-directional — dropping the
  // padding term from the compose reserve fails them (header
  // grows to y=56..196, list gap shrinks to 30dp), but
  // DOUBLE-counting it (2x padding) shrinks the header a
  // further 34dp (y=56..128, height 72dp) and widens the list
  // gap to 98dp, which still satisfies "gap >= 64" while
  // compose stays bottom-anchored (field bottom unchanged
  // y=286). The exact header height/bottom, list gap, and
  // field/send bottoms below therefore pin the reserve term
  // counted exactly once: body 284dp (640 - 56 app bar -
  // 300 keyboard) - reserve 114dp (24 padding + 56 row + 34
  // bottom inset) - 64dp list minimum = 106dp header cap,
  // and the header content exceeds the cap, so the cap is
  // the measured height.
  testWidgets(
      'bottom inset 34dp and keyboard 300dp together 360x640 '
      'two dead letters: no overflow, list minimum, retry works',
      (tester) async {
    final transport = _FlakyTransport();
    final controller = await _withDeadLetters(transport, 2);
    await _pumpChat(tester, controller,
        size: const Size(360, 640), bottomInset: 34, keyboardInset: 300);
    expect(tester.takeException(), isNull);
    const keyboardTop = 640.0 - 300;
    final fieldRect = tester.getRect(find.byType(TextField));
    final sendRect = tester.getRect(find.byIcon(Icons.send));
    // Above the inset-obscured top too, not just the keyboard.
    expect(fieldRect.bottom, lessThanOrEqualTo(keyboardTop - 34));
    expect(sendRect.bottom, lessThanOrEqualTo(keyboardTop - 34));
    // Anchored above keyboard plus inset, not floating away.
    expect(fieldRect.bottom, greaterThan(keyboardTop - 34 - 40));
    final headerRect =
        tester.getRect(find.byType(SingleChildScrollView).first);
    final composeTop =
        (fieldRect.top < sendRect.top - 16 ? fieldRect.top : sendRect.top - 16) -
            8;
    // Exact pin, both directions (see double-count guard
    // above): probe-measured header y=56..162 (height 106dp),
    // compose top y=226, list gap exactly 64dp, field
    // y=238..286, send icon y=250..274. Dropping the padding
    // term moves header bottom to y=196 / gap to 30dp;
    // double-counting it moves header bottom to y=128 / gap
    // to 98dp; either fails these closeTo assertions.
    expect(headerRect.top, closeTo(56, 0.01));
    expect(headerRect.height, closeTo(106, 0.01));
    expect(headerRect.bottom, closeTo(162, 0.01));
    expect(composeTop, closeTo(226, 0.01));
    expect(composeTop - headerRect.bottom, closeTo(64, 0.01));
    expect(fieldRect.top, closeTo(238, 0.01));
    expect(fieldRect.bottom, closeTo(286, 0.01));
    expect(sendRect.bottom, closeTo(274, 0.01));
    expect(composeTop - headerRect.bottom, greaterThanOrEqualTo(64 - 0.01));
    expect(headerRect.bottom, lessThanOrEqualTo(keyboardTop));

    transport.accepting = true;
    final firstRetry = find.widgetWithText(TextButton, 'Retry').first;
    await Scrollable.ensureVisible(tester.element(firstRetry),
        alignment: 0.5);
    await tester.pumpAndSettle();
    final retryRect = tester.getRect(firstRetry);
    expect(retryRect.center.dy, greaterThan(headerRect.top));
    expect(retryRect.center.dy, lessThan(headerRect.bottom));
    await tester.tap(firstRetry);
    await tester.pumpAndSettle();
    expect(controller.deadLetterIds, ['env-ui-2']);
    expect(tester.takeException(), isNull);
  });
}
