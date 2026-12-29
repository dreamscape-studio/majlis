import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/main.dart';
void main() {
  testWidgets('Arabic RTL navy-gold team home renders', (tester) async {
    await tester.pumpWidget(const MajlisApp());
    expect(find.text('مجلس — فريقك'), findsOneWidget);
    expect(find.text('بينفذ'), findsOneWidget);
  });
}
