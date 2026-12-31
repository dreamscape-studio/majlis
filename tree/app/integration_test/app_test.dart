// On-device smoke test (Android emulator / iOS simulator in
// .github/workflows/device-layers.yml). Real assertions only: the
// Arabic RTL navy-gold team home must render on a real device
// runtime, with no framework exception. Mirrors the proven
// test/widget_test.dart expectations so device and widget layers
// cannot drift apart silently.
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';
import 'package:majlis_app/main.dart';

void main() {
  IntegrationTestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('Majlis launches to Arabic RTL team home on device',
      (tester) async {
    await tester.pumpWidget(const MajlisApp(locale: Locale('ar')));
    // Bounded pumps instead of pumpAndSettle: entrance/odometer
    // animations are finite, but a settle wait would hang the
    // emulator job if a future animation ever repeats.
    await tester.pump();
    await tester.pump(const Duration(seconds: 2));

    expect(find.text('مجلس — فريقك'), findsOneWidget);
    expect(find.text('بينفذ'), findsOneWidget);
    expect(tester.takeException(), isNull);

    final context = tester.element(find.text('مجلس — فريقك'));
    expect(Directionality.of(context), TextDirection.rtl);
  });
}
