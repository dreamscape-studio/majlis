// Accessibility + RTL + large-text matrix for the real app home
// (lane4 2026-12-30). Screenshot matrix spec:
// tree/tools/release_gate/screenshot_matrix.json (144 cells, 1 golden).
// This test covers the cells runnable today: Arabic RTL home at
// small-phone and phone sizes, textScale 1.0 and 2.0, plus Flutter's
// accessibility guidelines. Locale wiring landed 2026-12-31
// (device locale, English fallback); per-locale direction/string
// checks live in test/locale_wiring_test.dart, full screenshot
// matrix cells remain NOT TESTED.
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/main.dart';

/// Same font loading as golden_home_test.dart: without a real Arabic
/// font the test font makes every glyph fontSize-wide and overflow
/// results are artifacts, not product truth.
Future<void> loadFonts() async {
  for (final (family, path) in [
    ('Roboto', '/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf'),
    ('MaterialIcons', 'build/unit_test_assets/fonts/MaterialIcons-Regular.otf'),
  ]) {
    final f = File(path);
    if (f.existsSync()) {
      final loader = FontLoader(family)
        ..addFont(Future.value(ByteData.sublistView(f.readAsBytesSync())));
      await loader.load();
    }
  }
}

void main() {
  setUpAll(loadFonts);
  for (final (name, size) in [
    ('small-phone 320x568', const Size(320, 568)),
    ('phone 430x932', const Size(430, 932)),
  ]) {
    for (final scale in [1.0, 2.0]) {
      testWidgets('home RTL no-overflow $name textScale $scale', (
        tester,
      ) async {
        tester.view.physicalSize = size;
        tester.view.devicePixelRatio = 1.0;
        tester.platformDispatcher.textScaleFactorTestValue = scale;
        addTearDown(tester.view.reset);
        addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);
        await tester.pumpWidget(const MajlisApp(locale: Locale('ar')));
        await tester.pump(const Duration(milliseconds: 500));
        expect(
          tester.takeException(),
          isNull,
          reason: 'layout overflow/exception at $name scale $scale',
        );
        final directionality = tester.widget<Directionality>(
          find
              .ancestor(
                of: find.byType(TeamHome),
                matching: find.byType(Directionality),
              )
              .first,
        );
        expect(directionality.textDirection, TextDirection.rtl);
      });
    }
  }

  testWidgets('home meets accessibility guidelines', (tester) async {
    final handle = tester.ensureSemantics();
    tester.view.physicalSize = const Size(430, 932);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(const MajlisApp(locale: Locale('ar')));
    await tester.pump(const Duration(milliseconds: 500));
    await expectLater(tester, meetsGuideline(androidTapTargetGuideline));
    await expectLater(tester, meetsGuideline(labeledTapTargetGuideline));
    await expectLater(tester, meetsGuideline(textContrastGuideline));
    handle.dispose();
  });
}
