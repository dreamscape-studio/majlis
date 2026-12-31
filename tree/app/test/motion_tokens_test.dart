// MajlisMotion token tests. Light unit tests; run on Actions.
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/design/motion_tokens.dart';

void main() {
  group('MajlisMotion tokens', () {
    test('durations are fast 160 / base 240 / slow 400 ms', () {
      expect(MajlisMotion.fast, const Duration(milliseconds: 160));
      expect(MajlisMotion.base, const Duration(milliseconds: 240));
      expect(MajlisMotion.slow, const Duration(milliseconds: 400));
    });

    test('premium curve endpoints and monotonic rise', () {
      expect(MajlisMotion.premium.transform(0), 0);
      expect(MajlisMotion.premium.transform(1), 1);
      var previous = 0.0;
      for (var i = 1; i <= 20; i++) {
        final value = MajlisMotion.premium.transform(i / 20);
        expect(value, greaterThanOrEqualTo(previous));
        expect(value, lessThanOrEqualTo(1));
        previous = value;
      }
    });

    test('spring curve endpoints and overshoots past 1', () {
      expect(MajlisMotion.spring.transform(0), 0);
      expect(MajlisMotion.spring.transform(1), 1);
      final samples = [
        for (var i = 1; i < 20; i++) MajlisMotion.spring.transform(i / 20),
      ];
      expect(samples.any((value) => value > 1), isTrue,
          reason: 'spring must overshoot then settle at 1');
    });
  });

  group('reduced motion helper', () {
    Future<Duration> resolve(WidgetTester tester,
        {required bool disableAnimations}) async {
      late Duration resolved;
      await tester.pumpWidget(
        MaterialApp(
          home: MediaQuery(
            data: MediaQueryData(disableAnimations: disableAnimations),
            child: Builder(
              builder: (context) {
                resolved =
                    MajlisMotion.duration(context, MajlisMotion.base);
                return const SizedBox.shrink();
              },
            ),
          ),
        ),
      );
      return resolved;
    }

    testWidgets('duration passes through normally', (tester) async {
      expect(await resolve(tester, disableAnimations: false),
          MajlisMotion.base);
    });

    testWidgets('duration is zero under disableAnimations',
        (tester) async {
      expect(await resolve(tester, disableAnimations: true), Duration.zero);
    });
  });
}
