// Q07 wiring: ChatScreen renders MajlisOdometerCounter fed by the
// real controller.messages.length — 0 before any message, rolling to
// the new real count after a loopback send, snapping (no roll) under
// reduced motion. Light widget tests; run on Actions (RAM gate:
// not run locally, screenshot NOT_RUN).
import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/chat/chat_controller.dart';
import 'package:majlis_app/features/chat/chat_screen.dart';
import 'package:majlis_app/features/design/odometer_counter.dart';
import 'package:majlis_app/l10n/generated/app_localizations.dart';

Widget harness(ChatController controller,
    {bool disableAnimations = false}) {
  return MaterialApp(
    locale: const Locale('ar'),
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
    builder: (context, child) => MediaQuery(
      data: MediaQuery.of(context)
          .copyWith(disableAnimations: disableAnimations),
      child: child!,
    ),
    home: Directionality(
      textDirection: TextDirection.rtl,
      child: ChatScreen(controller: controller),
    ),
  );
}

List<double> rollOffsets(WidgetTester tester) {
  return tester
      .widgetList<Transform>(find.descendant(
        of: find.byType(MajlisOdometerCounter),
        matching: find.byType(Transform),
      ))
      .map((transform) => transform.transform.getTranslation().y)
      .toList();
}

void main() {
  testWidgets('odometer shows real message count, rolls on send',
      (tester) async {
    final chat = ChatController.loopbackSelf();
    await tester.pumpWidget(harness(chat));
    await tester.pumpAndSettle();

    // Real state: no opened messages yet, spoken as one label.
    expect(find.byType(MajlisOdometerCounter), findsOneWidget);
    expect(find.bySemanticsLabel('الرسائل: 0'), findsOneWidget);
    expect(rollOffsets(tester), everyElement(0.0));

    await tester.enterText(find.byType(TextField), 'أول رسالة');
    await tester.tap(find.byTooltip('إرسال'));
    await tester.pumpAndSettle();

    // Count is controller.messages.length, not a seeded number.
    expect(chat.messages.length, 1);
    expect(find.bySemanticsLabel('الرسائل: 1'), findsOneWidget);
    expect(rollOffsets(tester), everyElement(0.0));
  });

  testWidgets('reduced motion: count snaps with no roll on send',
      (tester) async {
    final chat = ChatController.loopbackSelf();
    await tester.pumpWidget(harness(chat, disableAnimations: true));
    await tester.pumpAndSettle();
    expect(find.bySemanticsLabel('الرسائل: 0'), findsOneWidget);

    await tester.enterText(find.byType(TextField), 'رسالة');
    await tester.tap(find.byTooltip('إرسال'));
    // Send is async; settle it. The single-frame snap itself is
    // proven in odometer_counter_test; here the wired screen must
    // land on the new real value with no digit left mid-roll.
    await tester.pumpAndSettle();
    expect(chat.messages.length, 1);
    expect(find.bySemanticsLabel('الرسائل: 1'), findsOneWidget);
    expect(rollOffsets(tester), everyElement(0.0));
  });
}
