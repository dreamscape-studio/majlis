import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/knowledge/knowledge_strings.dart';
import 'package:majlis_app/features/knowledge/knowledge_strings_l10n.dart';
import 'package:majlis_app/l10n/generated/app_localizations.dart';

void main() {
  group('AppLocalizationsKnowledgeStrings slices 1-3', () {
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
      // Slice 2 members, Arabic exact-preserved.
      expect(s.filterMine, ar.filterMine);
      expect(s.filterStatus, ar.filterStatus);
      expect(s.filterDeliveries, ar.filterDeliveries);
      expect(s.filterImages, ar.filterImages);
      expect(s.filterLinksNotes, ar.filterLinksNotes);
      expect(s.sortNewest, ar.sortNewest);
      expect(s.sortName, ar.sortName);
      expect(s.sortLargest, ar.sortLargest);
      expect(s.sortOldest, ar.sortOldest);
      expect(s.showAll, ar.showAll);
      expect(s.updatesAvailable, ar.updatesAvailable);
      expect(s.noPermission, ar.noPermission);
      expect(s.cancelUpload, ar.cancelUpload);
      expect(s.removeLocal, ar.removeLocal);
      expect(s.tooLargeToPreview, ar.tooLargeToPreview);
      for (final n in [0, 1, 2, 5, 11, 100]) {
        expect(s.searchResultsCount(n), ar.searchResultsCount(n),
            reason: 'searchResultsCount($n)');
      }
      expect(s.noNew, ar.noNew);
      expect(s.filterEmpty, ar.filterEmpty);
      expect(s.openExternal('h'), ar.openExternal('h'));
      expect(s.view, ar.view);
      // Slice 3 members, Arabic exact-preserved.
      expect(s.refresh, ar.refresh);
      expect(s.cachedError('r', 't'), ar.cachedError('r', 't'));
      expect(s.justNow, ar.justNow);
      for (final n in [0, 1, 2, 5, 11, 100]) {
        expect(s.minutesAgo(n), ar.minutesAgo(n), reason: 'minutesAgo($n)');
        expect(s.hoursAgo(n), ar.hoursAgo(n), reason: 'hoursAgo($n)');
        expect(s.daysAgo(n), ar.daysAgo(n), reason: 'daysAgo($n)');
      }
      expect(s.sortBy, ar.sortBy);
      expect(s.fileType, ar.fileType);
      expect(s.addedOn, ar.addedOn);
      expect(s.unavailableHere, ar.unavailableHere);
      expect(s.previewUnavailable, ar.previewUnavailable);
      expect(s.proSection, ar.proSection);
      expect(s.idLabel, ar.idLabel);
      expect(s.hashLabel, ar.hashLabel);
      expect(s.detailNotFound, ar.detailNotFound);
      expect(s.loadMore, ar.loadMore);
      expect(s.showingCount(3, 9), ar.showingCount(3, 9));
      expect(s.staleCache('t'), ar.staleCache('t'));
      // Size units slice, Arabic exact-preserved vs the bundled fallback.
      for (final n in [0, 512, 1023, 1024, 1536, 1048576, 2621440]) {
        expect(s.formatSize(n), ar.formatSize(n), reason: 'formatSize($n)');
        expect(s.rawBytes(n), ar.rawBytes(n), reason: 'rawBytes($n)');
      }
    });

    test('size units resolve from each locale catalog, thresholds exact', () {
      const en = EnglishKnowledgeStrings();
      // English fallback preserves the former formatBytes output exactly.
      expect(en.formatSize(512), '512 B');
      expect(en.formatSize(1536), '1.5 KB');
      expect(en.formatSize(2621440), '2.5 MB');
      expect(en.rawBytes(1536), '1536 B');
      for (final locale in AppLocalizations.supportedLocales) {
        final s = AppLocalizationsKnowledgeStrings(
            lookupAppLocalizations(locale));
        expect(s.formatSize(512), contains('512'), reason: '$locale bytes');
        expect(s.formatSize(1536), contains('1.5'), reason: '$locale KB');
        expect(s.formatSize(2621440), contains('2.5'), reason: '$locale MB');
        expect(s.rawBytes(1536), contains('1536'), reason: '$locale raw');
      }
      final fr = AppLocalizationsKnowledgeStrings(
          lookupAppLocalizations(const Locale('fr')));
      expect(fr.formatSize(1536), '1.5 Ko');
      final ru = AppLocalizationsKnowledgeStrings(
          lookupAppLocalizations(const Locale('ru')));
      expect(ru.formatSize(2621440), '2.5 МБ');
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
        expect(s.searchResultsCount(3), contains('3'),
            reason: '$locale searchResultsCount');
        expect(s.openExternal('h'), contains('h'),
            reason: '$locale openExternal');
        if (locale.languageCode != 'en') {
          expect(s.title, isNot(en.title),
              reason: '$locale title must not fall back to English');
          expect(s.searchHint, isNot(en.searchHint),
              reason: '$locale searchHint must not fall back to English');
          expect(s.filterMine, isNot(en.filterMine),
              reason: '$locale filterMine must not fall back to English');
          expect(s.view, isNot(en.view),
              reason: '$locale view must not fall back to English');
        }
      }
    });

    test('non-Arabic locales resolve slice 3 from their own catalog', () {
      final s = AppLocalizationsKnowledgeStrings(
          lookupAppLocalizations(const Locale('fr')));
      const en = EnglishKnowledgeStrings();
      expect(s.refresh, isNot(en.refresh));
      expect(s.minutesAgo(2), contains('2'));
      expect(s.minutesAgo(2), isNot(en.minutesAgo(2)));
      expect(s.title, 'Connaissances et fichiers');
    });
  });
}
