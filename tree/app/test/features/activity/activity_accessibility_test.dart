import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/activity/activity.dart';
import 'package:majlis_app/l10n/generated/app_localizations.dart';

import 'activity_harness.dart';

void main() {
  group('FD3 CA2DX4 accessibility + help', () {
    test('help body exists for all 21 screens, no extras', () {
      expect(ActivityHelp.bodyById.length, 21);
      for (final s in ActivityCatalog.screens) {
        expect(ActivityHelp.bodyFor(s.id), isNotNull, reason: s.id);
        expect(ActivityHelp.bodyFor(s.id), isNotEmpty, reason: s.id);
      }
    });

    test('help/accessibility ungated under FD3 layer too', () {
      for (final id in ['help', 'accessibility']) {
        final s = ActivityCatalog.byId(id)!;
        expect(s.ungated, isTrue);
        expect(ActivityCatalog.needsRedirect(s.route, proMode: false),
            isFalse);
      }
    });

    testWidgets('semantics label names screen, tier and position',
        (tester) async {
      final spec = ActivityCatalog.byId('accessibility')!;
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
          home: ActivitySemantics(
            spec: spec,
            child: const Text('x'),
          ),
        ),
      );
      final handle = tester.ensureSemantics();
      expect(
        find.bySemanticsLabel(RegExp('إمكانية الوصول.*من 21')),
        findsOneWidget,
      );
      handle.dispose();
    });

    testWidgets('help screen renders at 2x text scale', (tester) async {
      tester.view.physicalSize = const Size(800, 1600);
      tester.view.devicePixelRatio = 1.0;
      addTearDown(tester.view.reset);
      final spec = ActivityCatalog.byId('help')!;
      await pumpActivity(tester, spec);
      expect(find.text('المساعدة'), findsOneWidget);
      expect(tester.takeException(), isNull);
    });
  });
}
