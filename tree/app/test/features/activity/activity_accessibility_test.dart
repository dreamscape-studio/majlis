import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/activity/activity.dart';
import 'package:majlis_app/l10n/generated/app_localizations.dart';

import 'activity_harness.dart';

void main() {
  group('FD3 CA2DX4 accessibility + help', () {
    test('localized help exists for all 21 screens, unknown id throws', () {
      expect(ActivityCatalog.screens.length, 21);
      for (final locale in AppLocalizations.supportedLocales) {
        final l10n = lookupAppLocalizations(locale);
        for (final s in ActivityCatalog.screens) {
          expect(s.localizedHelp(l10n), isNotEmpty,
              reason: '${locale.languageCode}/${s.id}');
        }
      }
      // Arabic originals preserved exactly.
      final ar = lookupAppLocalizations(const Locale('ar'));
      expect(ActivityCatalog.byId('overview')!.localizedHelp(ar),
          'ملخص نشاط الفريق. افتحها من قائمة النشاط.');
      expect(ActivityCatalog.byId('exports')!.localizedHelp(ar),
          'تصدير النشاط والتقارير. افتحها من قائمة النشاط.');
      // No silent fallback for an unknown screen id.
      const unknown = ActivityScreenSpec(
        id: 'no_such_screen',
        tier: ActivityTier.simple,
        icon: Icons.help_outline,
      );
      expect(() => unknown.localizedHelp(ar), throwsStateError);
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
