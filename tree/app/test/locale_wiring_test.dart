// Locale wiring (2026-12-31): device locale among the 14 launch
// locales wins, otherwise English; ar/fa/ur render RTL, others LTR;
// ARB strings resolve through AppLocalizations.
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/l10n/generated/app_localizations.dart';
import 'package:majlis_app/main.dart';

Future<BuildContext> _pump(
  WidgetTester tester, {
  List<Locale>? deviceLocales,
  Locale? locale,
}) async {
  if (deviceLocales != null) {
    tester.platformDispatcher.localesTestValue = deviceLocales;
    addTearDown(tester.platformDispatcher.clearLocalesTestValue);
  }
  await tester.pumpWidget(MajlisApp(locale: locale));
  await tester.pump(const Duration(milliseconds: 500));
  return tester.element(find.byType(TeamHome));
}

void main() {
  testWidgets('device fr resolves fr LTR with French catalog strings',
      (tester) async {
    final context = await _pump(tester, deviceLocales: [const Locale('fr', 'CA')]);
    expect(Localizations.localeOf(context).languageCode, 'fr');
    expect(Directionality.of(context), TextDirection.ltr);
    expect(AppLocalizations.of(context).settings, 'Paramètres');
    expect(AppLocalizations.of(context).homeTitle,
        'Majlis — votre équipe');
  });

  testWidgets('device unsupported (ko/id) falls back to English LTR',
      (tester) async {
    final context = await _pump(
        tester, deviceLocales: [const Locale('ko'), const Locale('id')]);
    expect(Localizations.localeOf(context).languageCode, 'en');
    expect(Directionality.of(context), TextDirection.ltr);
    expect(AppLocalizations.of(context).settings, 'Settings');
  });

  testWidgets('device ar-EG resolves Arabic full RTL', (tester) async {
    final context = await _pump(tester, deviceLocales: [const Locale('ar', 'EG')]);
    expect(Localizations.localeOf(context).languageCode, 'ar');
    expect(Directionality.of(context), TextDirection.rtl);
    expect(AppLocalizations.of(context).appName, 'مجلس');
  });

  testWidgets('explicit fa locale renders RTL, ja renders LTR',
      (tester) async {
    var context = await _pump(tester, locale: const Locale('fa'));
    expect(Directionality.of(context), TextDirection.rtl);
    context = await _pump(tester, locale: const Locale('ja'));
    expect(Localizations.localeOf(context).languageCode, 'ja');
    expect(Directionality.of(context), TextDirection.ltr);
  });

  testWidgets('all 14 supported locales load catalog strings',
      (tester) async {
    for (final code in [
      'ar', 'en', 'fr', 'es', 'de', 'pt', 'it',
      'ru', 'tr', 'fa', 'ur', 'hi', 'zh', 'ja',
    ]) {
      final context = await _pump(tester, locale: Locale(code));
      expect(Localizations.localeOf(context).languageCode, code,
          reason: code);
      expect(AppLocalizations.of(context).settings, isNotEmpty,
          reason: code);
      expect(
        Directionality.of(context),
        ['ar', 'fa', 'ur'].contains(code)
            ? TextDirection.rtl
            : TextDirection.ltr,
        reason: code,
      );
    }
  });
}
