// Home remaining strings l10n (2026-12-31): the last 7 hard-coded
// occurrences in team_home_screen.dart (3 member names, 3 avatar
// labels, '72%' progress semantics) extracted to 2 pattern keys
// homeMemberName/homeProgressPercent (208 -> 210 x14 locales);
// avatar labels are the numeric member id interpolated, not text.
// Percent placement follows each locale's homeProgressGates form
// (tr prefix %, de/fr space, fa ٪).
import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/l10n/generated/app_localizations.dart';

void main() {
  group('home remaining strings l10n', () {
    test('originals preserved exactly', () {
      final en = lookupAppLocalizations(const Locale('en'));
      expect(en.homeMemberName(7), 'Muse 7');
      expect(en.homeMemberName(16), 'Muse 16');
      expect(en.homeMemberName(20), 'Muse 20');
      expect(en.homeProgressPercent(72), '72%');
      final ar = lookupAppLocalizations(const Locale('ar'));
      expect(ar.homeMemberName(7), 'Muse 7');
      expect(ar.homeProgressPercent(72), '72%');
    });

    test('locale percent forms', () {
      expect(lookupAppLocalizations(const Locale('tr'))
          .homeProgressPercent(72), '%72');
      expect(lookupAppLocalizations(const Locale('de'))
          .homeProgressPercent(72), '72 %');
      expect(lookupAppLocalizations(const Locale('fr'))
          .homeProgressPercent(72), '72 %');
      expect(lookupAppLocalizations(const Locale('fa'))
          .homeProgressPercent(72), '72٪');
    });

    test('all 14 locales carry both keys', () {
      const codes = [
        'ar', 'en', 'fr', 'es', 'de', 'pt', 'it',
        'ru', 'tr', 'fa', 'ur', 'hi', 'zh', 'ja',
      ];
      for (final code in codes) {
        final l10n = lookupAppLocalizations(Locale(code));
        expect(l10n.homeMemberName(7), contains('7'), reason: code);
        expect(l10n.homeProgressPercent(72), contains('72'),
            reason: code);
        expect(l10n.homeProgressPercent(72),
            anyOf(contains('%'), contains('٪')), reason: code);
      }
    });
  });
}
