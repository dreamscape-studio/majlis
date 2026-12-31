// Activity stub l10n (2026-12-31): the prod-wired StubActivityRepository
// event (Arabic title + English detail in every locale) extracted to
// 2 new activityStub* ARB keys (200 -> 202) + appName reuse for the
// actor; strings injected from AppLocalizations in the router.
import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/l10n/generated/app_localizations.dart';

void main() {
  group('activity stub strings l10n', () {
    test('Arabic title and English detail preserved exactly', () {
      final ar = lookupAppLocalizations(const Locale('ar'));
      expect(ar.activityStubTitle, 'بيانات تجريبية');
      expect(ar.appName, 'مجلس');
      final en = lookupAppLocalizations(const Locale('en'));
      expect(en.activityStubTitle, 'Sample data');
      expect(en.activityStubDetail, 'Stub data — not real activity.');
      expect(en.appName, 'Majlis');
    });

    test('all 14 locales carry both keys, no English fallback', () {
      final en = lookupAppLocalizations(const Locale('en'));
      const codes = [
        'ar', 'en', 'fr', 'es', 'de', 'pt', 'it',
        'ru', 'tr', 'fa', 'ur', 'hi', 'zh', 'ja',
      ];
      for (final code in codes) {
        final l10n = lookupAppLocalizations(Locale(code));
        expect(l10n.activityStubTitle, isNotEmpty,
            reason: '$code activityStubTitle');
        expect(l10n.activityStubDetail, isNotEmpty,
            reason: '$code activityStubDetail');
        if (code != 'en') {
          expect(l10n.activityStubTitle, isNot(en.activityStubTitle),
              reason: '$code activityStubTitle must not fall back');
          expect(l10n.activityStubDetail, isNot(en.activityStubDetail),
              reason: '$code activityStubDetail must not fall back');
        }
      }
    });
  });
}
