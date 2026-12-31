import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:majlis_app/features/activity/activity.dart';
import 'package:majlis_app/l10n/generated/app_localizations.dart';

/// Test harness: one pump helper + deterministic events for every
/// Activity suite. No suite builds its own fixtures (dedupe).
ActivityEvent ev(String id, {String screenId = 'overview', int minute = 0}) =>
    ActivityEvent(
      id: id,
      screenId: screenId,
      kind: ActivityKind.message,
      title: 'حدث $id',
      actor: 'القائد',
      at: DateTime(2026, 12, 30, 12, minute),
    );

Future<ActivityController> pumpActivity(
  WidgetTester tester,
  ActivityScreenSpec spec, {
  List<ActivityEvent> events = const [],
  String locale = 'ar',
}) async {
  final controller = ActivityController(
    InMemoryActivityRepository({spec.id: events}),
  );
  await controller.load(spec.id);
  await tester.pumpWidget(
    MaterialApp(
      locale: Locale(locale),
      supportedLocales: AppLocalizations.supportedLocales,
      localizationsDelegates: const [
        AppLocalizations.delegate,
        GlobalMaterialLocalizations.delegate,
        GlobalWidgetsLocalizations.delegate,
        GlobalCupertinoLocalizations.delegate,
      ],
      home: Directionality(
        textDirection: const {'ar', 'fa', 'ur'}.contains(locale)
            ? TextDirection.rtl
            : TextDirection.ltr,
        child: ActivityScreen(spec: spec, controller: controller),
      ),
    ),
  );
  await tester.pumpAndSettle();
  return controller;
}

Future<void> pumpIndex(
  WidgetTester tester, {
  required bool proMode,
  void Function(ActivityScreenSpec)? onOpen,
  String locale = 'ar',
}) async {
  // Tall surface so the lazy ListView builds every tile.
  tester.view.physicalSize = const Size(800, 4000);
  tester.view.devicePixelRatio = 1.0;
  addTearDown(tester.view.reset);
  await tester.pumpWidget(
    MaterialApp(
      locale: Locale(locale),
      supportedLocales: AppLocalizations.supportedLocales,
      localizationsDelegates: const [
        AppLocalizations.delegate,
        GlobalMaterialLocalizations.delegate,
        GlobalWidgetsLocalizations.delegate,
        GlobalCupertinoLocalizations.delegate,
      ],
      home: Directionality(
        textDirection: const {'ar', 'fa', 'ur'}.contains(locale)
            ? TextDirection.rtl
            : TextDirection.ltr,
        child: ActivityIndexScreen(
          proMode: proMode,
          onOpen: onOpen ?? (_) {},
        ),
      ),
    ),
  );
  await tester.pumpAndSettle();
}
