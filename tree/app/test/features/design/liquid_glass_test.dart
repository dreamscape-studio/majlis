// Liquid-glass layer must be present in the shipped screens, not
// only in the style library (Nero, 2026-12-30).
import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/design/liquid_glass.dart';
import 'package:majlis_app/features/home/team_home_screen.dart';
import 'package:majlis_app/l10n/generated/app_localizations.dart';

void main() {
  test('tokens keep navy-gold identity under glass', () {
    expect(MajlisGlass.navy, const Color(0xFF0A1628));
    expect(MajlisGlass.gold, const Color(0xFFD4AF37));
    expect(MajlisGlass.blurSigma, 22.0);
    expect(MajlisGlass.fill.a, lessThan(1));
  });

  testWidgets('team home renders glass surfaces with backdrop blur',
      (tester) async {
    await tester.pumpWidget(
      const MaterialApp(
        // Home chrome resolves through AppLocalizations now.
        locale: Locale('ar'),
        supportedLocales: AppLocalizations.supportedLocales,
        localizationsDelegates: [
          AppLocalizations.delegate,
          GlobalMaterialLocalizations.delegate,
          GlobalWidgetsLocalizations.delegate,
          GlobalCupertinoLocalizations.delegate,
        ],
        home: Directionality(
          textDirection: TextDirection.rtl,
          child: TeamHome(),
        ),
      ),
    );
    expect(find.byType(GlassBackground), findsOneWidget);
    expect(find.byType(GlassSurface), findsNWidgets(6));
    expect(find.byType(BackdropFilter), findsNWidgets(6));
    expect(find.byType(AgentStateChip), findsNWidgets(4));
    expect(find.byType(GoldAction), findsOneWidget);
  });

  testWidgets('reduced transparency falls back to solid, no blur',
      (tester) async {
    MajlisGlass.reducedTransparency = true;
    addTearDown(() => MajlisGlass.reducedTransparency = false);
    await tester.pumpWidget(
      const MaterialApp(home: GlassSurface(child: Text('مجلس'))),
    );
    expect(find.byType(BackdropFilter), findsNothing);
  });
}
