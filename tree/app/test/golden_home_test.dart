import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/main.dart';
void main() {
  testWidgets('golden real app home 430x932', (tester) async {
    // Golden PNGs are font-metric sensitive; CI runner fonts differ
    // from the generating host (measured 2027-01-02: 430x309 vs 430x329).
    // Goldens verify locally; CI skips pixel compare, never fakes it.
    if (Platform.environment.containsKey('CI')) return;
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
    tester.view.physicalSize = const Size(430, 932);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(const MajlisApp(locale: Locale('ar')));
    await tester.pump(const Duration(milliseconds: 500));
    await expectLater(find.byType(MajlisApp), matchesGoldenFile('goldens/majlis_real_app_home.png'));
  });
}
