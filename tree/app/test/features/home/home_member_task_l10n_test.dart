// Home member task l10n (2026-12-31): the last census C=3 hard-coded
// Arabic member task strings in team_home_screen.dart extracted to
// 3 new homeMemberTask* ARB keys (202 -> 205 x14 locales); member
// names/labels stay data. Census after: A-ui=0, B=126 knowledge
// ar/en fallback classes only, C-mock=0.
import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/l10n/generated/app_localizations.dart';

void main() {
  group('home member task strings l10n', () {
    test('Arabic originals preserved exactly', () {
      final ar = lookupAppLocalizations(const Locale('ar'));
      expect(ar.homeMemberTaskReview, 'مراجعة شرائح مجلس قبل الدمج');
      expect(ar.homeMemberTaskGuide, 'بيجهز دليل التطبيق والاختبارات');
      expect(ar.homeMemberTaskAwaitingReview, 'منتظر مراجعة غير المنفذ');
      final en = lookupAppLocalizations(const Locale('en'));
      expect(en.homeMemberTaskReview,
          'Reviewing Majlis slices before merge');
      expect(en.homeMemberTaskGuide,
          'Preparing the app guide and tests');
      expect(en.homeMemberTaskAwaitingReview,
          'Waiting for non-executor review');
    });

    test('all 14 locales carry all 3 keys, no English fallback', () {
      final en = lookupAppLocalizations(const Locale('en'));
      const codes = [
        'ar', 'en', 'fr', 'es', 'de', 'pt', 'it',
        'ru', 'tr', 'fa', 'ur', 'hi', 'zh', 'ja',
      ];
      for (final code in codes) {
        final l10n = lookupAppLocalizations(Locale(code));
        final values = [
          l10n.homeMemberTaskReview,
          l10n.homeMemberTaskGuide,
          l10n.homeMemberTaskAwaitingReview,
        ];
        final enValues = [
          en.homeMemberTaskReview,
          en.homeMemberTaskGuide,
          en.homeMemberTaskAwaitingReview,
        ];
        for (var i = 0; i < values.length; i++) {
          expect(values[i], isNotEmpty, reason: '$code key $i');
          if (code != 'en') {
            expect(values[i], isNot(enValues[i]),
                reason: '$code key $i must not fall back');
          }
        }
      }
    });
  });
}
