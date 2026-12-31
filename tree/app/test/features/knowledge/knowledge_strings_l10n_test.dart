import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/knowledge/knowledge_strings.dart';
import 'package:majlis_app/features/knowledge/knowledge_strings_l10n.dart';
import 'package:majlis_app/l10n/generated/app_localizations.dart';

void main() {
  group('AppLocalizationsKnowledgeStrings slice 1', () {
    test('Arabic catalog values preserve the bundled Arabic exactly', () {
      final s = AppLocalizationsKnowledgeStrings(
          lookupAppLocalizations(const Locale('ar')));
      const ar = ArabicKnowledgeStrings();
      expect(s.title, ar.title);
      expect(s.searchHint, ar.searchHint);
      expect(s.empty, ar.empty);
      expect(s.noResults('x'), ar.noResults('x'));
      expect(s.clearSearch, ar.clearSearch);
      expect(s.loading, ar.loading);
      expect(s.offline('t'), ar.offline('t'));
      for (final n in [0, 1, 2, 5, 11, 100]) {
        expect(s.updated(n), ar.updated(n), reason: 'updated($n)');
      }
      expect(s.replaced, ar.replaced);
      expect(s.isNew, ar.isNew);
      expect(s.uploading(42), ar.uploading(42));
      expect(s.uploadFailed, ar.uploadFailed);
      expect(s.retry, ar.retry);
      expect(s.download, ar.download);
      expect(s.copyName, ar.copyName);
      expect(s.copyId, ar.copyId);
      expect(s.copied, ar.copied);
      expect(s.newerVersion, ar.newerVersion);
      expect(s.reload, ar.reload);
      expect(s.usage('1', '2'), ar.usage('1', '2'));
      expect(s.filterAll, ar.filterAll);
      expect(s.cancel, ar.cancel);
      // Not yet extracted: Arabic fallback, not English.
      expect(s.filterMine, ar.filterMine);
      expect(s.justNow, ar.justNow);
    });

    test('every locale resolves slice-1 strings from its own catalog', () {
      const en = EnglishKnowledgeStrings();
      for (final locale in AppLocalizations.supportedLocales) {
        final s = AppLocalizationsKnowledgeStrings(
            lookupAppLocalizations(locale));
        expect(s.title, isNotEmpty, reason: '$locale title');
        expect(s.noResults('q'), contains('q'), reason: '$locale noResults');
        expect(s.uploading(7), contains('7'), reason: '$locale uploading');
        expect(s.updated(3), contains('3'), reason: '$locale updated');
        if (locale.languageCode != 'en') {
          expect(s.title, isNot(en.title),
              reason: '$locale title must not fall back to English');
          expect(s.searchHint, isNot(en.searchHint),
              reason: '$locale searchHint must not fall back to English');
        }
      }
    });

    test('non-Arabic locales delegate unextracted members to English', () {
      final s = AppLocalizationsKnowledgeStrings(
          lookupAppLocalizations(const Locale('fr')));
      const en = EnglishKnowledgeStrings();
      expect(s.filterMine, en.filterMine);
      expect(s.minutesAgo(2), en.minutesAgo(2));
      expect(s.title, 'Connaissances et fichiers');
    });
  });
}
