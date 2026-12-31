// MajlisOdometerCounter tests (Q07). Light widget tests; run on
// Actions (RAM gate: not run locally, screenshot NOT_RUN).
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/design/motion_tokens.dart';
import 'package:majlis_app/features/design/odometer_counter.dart';

Widget harness(Widget child, {bool disableAnimations = false}) {
  return MaterialApp(
    home: MediaQuery(
      data: MediaQueryData(disableAnimations: disableAnimations),
      child: Scaffold(body: Center(child: child)),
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
  group('MajlisOdometerCounter', () {
    testWidgets('shows the real value immediately, no count-up seed',
        (tester) async {
      await tester.pumpWidget(
          harness(const MajlisOdometerCounter(value: 42)));
      // Spoken as one grouped number.
      expect(find.bySemanticsLabel('42'), findsOneWidget);
      // Settled on first frame: no digit is mid-roll.
      expect(rollOffsets(tester), everyElement(0.0));
    });

    testWidgets('groups thousands and speaks label + value',
        (tester) async {
      await tester.pumpWidget(harness(
          const MajlisOdometerCounter(value: 1234, label: 'members')));
      expect(find.bySemanticsLabel('members: 1,234'), findsOneWidget);
      expect(find.text(','), findsOneWidget);
      expect(find.text('members'), findsOneWidget);
    });

    testWidgets('negative value renders sign and grouped digits',
        (tester) async {
      await tester.pumpWidget(
          harness(const MajlisOdometerCounter(value: -1234)));
      expect(find.bySemanticsLabel('-1,234'), findsOneWidget);
      expect(find.text('-'), findsOneWidget);
    });

    testWidgets('value change rolls then settles on the new value',
        (tester) async {
      await tester.pumpWidget(
          harness(const MajlisOdometerCounter(value: 5)));
      await tester.pumpWidget(
          harness(const MajlisOdometerCounter(value: 8)));
      await tester.pump(MajlisMotion.slow ~/ 2);
      // Mid-roll: the ones column is between digits.
      expect(rollOffsets(tester).any((dy) => dy != 0), isTrue);
      await tester.pumpAndSettle();
      expect(find.bySemanticsLabel('8'), findsOneWidget);
      expect(rollOffsets(tester), everyElement(0.0));
    });

    testWidgets('reduced motion snaps with no intermediate roll',
        (tester) async {
      await tester.pumpWidget(harness(
          const MajlisOdometerCounter(value: 5),
          disableAnimations: true));
      await tester.pumpWidget(harness(
          const MajlisOdometerCounter(value: 8),
          disableAnimations: true));
      await tester.pump();
      expect(find.bySemanticsLabel('8'), findsOneWidget);
      expect(rollOffsets(tester), everyElement(0.0));
    });

    testWidgets('digits stay LTR inside an RTL screen', (tester) async {
      await tester.pumpWidget(harness(const Directionality(
        textDirection: TextDirection.rtl,
        child: MajlisOdometerCounter(value: 10),
      )));
      // Tens digit ('1', first in tree order) sits left of ones ('0').
      final tens = tester.getCenter(find.text('1').first);
      final ones = tester.getCenter(find.text('0'));
      expect(tens.dx, lessThan(ones.dx));
    });
  });
}
