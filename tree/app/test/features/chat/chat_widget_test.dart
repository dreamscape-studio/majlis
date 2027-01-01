// Chat UI: send through the loopback and see the opened message,
// incoming peer message on refresh, RTL + Arabic strings, Simple vs
// Pro diagnostics.
import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/chat/chat_controller.dart';
import 'package:majlis_app/features/chat/chat_screen.dart';
import 'package:majlis_app/features/chat/relay_transport.dart';
import 'package:majlis_app/features/chat/sealed_envelope.dart';
import 'package:majlis_app/l10n/generated/app_localizations.dart';

Widget harness(ChatController controller,
    {bool proMode = false, Locale locale = const Locale('ar')}) {
  return MaterialApp(
    locale: locale,
    supportedLocales: AppLocalizations.supportedLocales,
    localizationsDelegates: const [
      AppLocalizations.delegate,
      GlobalMaterialLocalizations.delegate,
      GlobalWidgetsLocalizations.delegate,
      GlobalCupertinoLocalizations.delegate,
    ],
    theme: ThemeData(
      brightness: Brightness.dark,
      scaffoldBackgroundColor: const Color(0xFF0A1628),
      colorScheme: const ColorScheme.dark(
        primary: Color(0xFFD4AF37),
        surface: Color(0xFF12233F),
      ),
      useMaterial3: true,
    ),
    // No hardcoded Directionality: direction must come from the
    // localization delegates above (ar -> RTL, de -> LTR), exactly
    // as in main.dart. Forcing RTL here masked delegate/locale
    // failures -- and on the remote line the delegates were
    // missing entirely, so AppLocalizations.of threw in
    // ChatScreen while pipefail-less CI stayed green
    // (false-green, 2027-01-01). The direction test below pins
    // both directions so removing a delegate fails loudly.
    home: ChatScreen(controller: controller, proMode: proMode),
  );
}

void main() {
  testWidgets('send in self-loopback shows the opened message + notice', (
    tester,
  ) async {
    final chat = ChatController.loopbackSelf();
    await tester.pumpWidget(harness(chat));
    await tester.pumpAndSettle();

    expect(find.text('المحادثة'), findsOneWidget);
    // Direction from the delegates, not the harness: ar is RTL.
    expect(
      Directionality.of(tester.element(find.byType(ChatScreen))),
      TextDirection.rtl,
    );
    expect(find.textContaining('محادثة محلية تجريبية'), findsOneWidget);
    expect(find.text('لا رسائل بعد — اكتب أول رسالة'), findsOneWidget);

    await tester.enterText(find.byType(TextField), 'أول رسالة');
    await tester.tap(find.byTooltip('إرسال'));
    await tester.pumpAndSettle();

    expect(find.text('أول رسالة'), findsOneWidget);
    expect(chat.messages.single.text, 'أول رسالة');
    // Compose field cleared after send.
    expect(find.widgetWithText(TextField, 'أول رسالة'), findsNothing);
  });

  testWidgets('incoming peer message appears after refresh', (tester) async {
    final relay = LoopbackRelayTransport();
    final me = DeviceIdentity.generate();
    final peer = DeviceIdentity.generate();
    final chat = ChatController(
      transport: relay,
      identity: me,
      peerPublicKeyB64: peer.publicKeyB64,
      myQueue: 'me',
      peerQueue: 'peer',
    );
    await tester.pumpWidget(harness(chat));
    await tester.pumpAndSettle();

    // Peer seals to me and enqueues on my queue (relay sees no plaintext).
    final envelope = sealAuthenticatedMessage(
      sender: peer,
      recipientPublicKeyB64: me.publicKeyB64,
      messageId: 'peer-1',
      plaintext: 'رسالة من الطرف الآخر',
    );
    await relay.enqueue('me', envelope.serialize());

    await tester.tap(find.byIcon(Icons.refresh));
    await tester.pumpAndSettle();
    expect(find.text('رسالة من الطرف الآخر'), findsOneWidget);
  });

  testWidgets('Pro shows envelope diagnostics; Simple hides them', (
    tester,
  ) async {
    final proChat = ChatController.loopbackSelf();
    await tester.pumpWidget(harness(proChat, proMode: true));
    await tester.pumpAndSettle();
    await tester.enterText(find.byType(TextField), 'تشخيص');
    await tester.tap(find.byTooltip('إرسال'));
    await tester.pumpAndSettle();
    expect(find.textContaining('المغلّف المختوم'), findsOneWidget);

    final simpleChat = ChatController.loopbackSelf();
    await tester.pumpWidget(harness(simpleChat));
    await tester.pumpAndSettle();
    await tester.enterText(find.byType(TextField), 'بسيط');
    await tester.tap(find.byTooltip('إرسال'));
    await tester.pumpAndSettle();
    expect(find.text('بسيط'), findsOneWidget);
    expect(find.textContaining('المغلّف المختوم'), findsNothing);
  });

  testWidgets('non-ar locale renders its ARB chat strings (de)', (
    tester,
  ) async {
    final chat = ChatController.loopbackSelf();
    await tester.pumpWidget(harness(chat, locale: const Locale('de')));
    await tester.pumpAndSettle();

    expect(find.text('Chat'), findsOneWidget);
    expect(
      find.text('Noch keine Nachrichten — schreiben Sie die erste'),
      findsOneWidget,
    );
    expect(find.byTooltip('Senden'), findsOneWidget);
    // No Arabic fallback leaking through the old strings classes.
    expect(find.text('المحادثة'), findsNothing);
    // Direction from the delegates, not the harness: de is LTR.
    // A hardcoded RTL wrapper (the old harness) fails this.
    expect(
      Directionality.of(tester.element(find.byType(ChatScreen))),
      TextDirection.ltr,
    );
  });
}
