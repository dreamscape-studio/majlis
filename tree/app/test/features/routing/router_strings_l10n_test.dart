// Router chrome l10n (2026-12-31): 9 hardcoded occurrences in
// majlis_router.dart (settings Pro toggle, Pro screen, not-found)
// extracted to 7 new router* ARB keys (189 -> 196), all 14 locales.
import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/l10n/generated/app_localizations.dart';

void main() {
  group('router strings l10n', () {
    test('Arabic catalog preserves the hardcoded Arabic exactly', () {
      final l10n = lookupAppLocalizations(const Locale('ar'));
      expect(l10n.routerProMode, 'وضع المحترفين');
      expect(l10n.routerProModeOnSubtitle, 'الشاشات العميقة مفتوحة');
      expect(
        l10n.routerProModeOffSubtitle,
        'السطح البسيط فقط — فعّله للشاشات العميقة',
      );
      expect(l10n.routerProTools, 'أدوات المحترفين');
      expect(l10n.routerProToolsBody, 'شاشات العمق تصل مع شرائحها');
      expect(l10n.routerNotFound, 'الصفحة دي مش موجودة');
      expect(l10n.routerBackToTeam, 'رجوع للفريق');
    });

    test('every locale resolves router strings from its own catalog', () {
      final en = lookupAppLocalizations(const Locale('en'));
      for (final locale in AppLocalizations.supportedLocales) {
        final l10n = lookupAppLocalizations(locale);
        final code = locale.languageCode;
        expect(l10n.routerProMode, isNotEmpty, reason: '$code routerProMode');
        expect(l10n.routerProModeOnSubtitle, isNotEmpty,
            reason: '$code routerProModeOnSubtitle');
        expect(l10n.routerProModeOffSubtitle, isNotEmpty,
            reason: '$code routerProModeOffSubtitle');
        expect(l10n.routerProTools, isNotEmpty,
            reason: '$code routerProTools');
        expect(l10n.routerProToolsBody, isNotEmpty,
            reason: '$code routerProToolsBody');
        expect(l10n.routerNotFound, isNotEmpty,
            reason: '$code routerNotFound');
        expect(l10n.routerBackToTeam, isNotEmpty,
            reason: '$code routerBackToTeam');
        if (code != 'en') {
          // No silent English fallback for the router chrome.
          expect(l10n.routerProMode, isNot(en.routerProMode),
              reason: '$code routerProMode must not fall back to English');
          expect(l10n.routerProTools, isNot(en.routerProTools),
              reason: '$code routerProTools must not fall back');
          expect(l10n.routerNotFound, isNot(en.routerNotFound),
              reason: '$code routerNotFound must not fall back');
          expect(l10n.routerBackToTeam, isNot(en.routerBackToTeam),
              reason: '$code routerBackToTeam must not fall back');
        }
      }
    });
  });
}
