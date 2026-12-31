import '../../l10n/generated/app_localizations.dart';
import 'knowledge_strings.dart';

/// Knowledge strings backed by the ARB catalogs (slice 1 of the
/// knowledge_strings extraction, 2026-12-31): the first 20 members
/// (title..filterAll, in interface order) plus retry/cancel — which
/// reuse the existing catalog keys — resolve from [AppLocalizations]
/// in all 14 locales, no locale falls back for them. The remaining
/// 38 members still delegate to the bundled ar/en strings (Arabic
/// for the ar locale, English otherwise) until the next slices land;
/// screens keep reading through [KnowledgeStrings] unchanged.
class AppLocalizationsKnowledgeStrings implements KnowledgeStrings {
  AppLocalizationsKnowledgeStrings(this.l10n, {KnowledgeStrings? fallback})
      : fallback = fallback ??
            (l10n.localeName.startsWith('ar')
                ? const ArabicKnowledgeStrings()
                : const EnglishKnowledgeStrings());

  final AppLocalizations l10n;

  /// Bundled ar/en strings for members not yet in the catalogs.
  final KnowledgeStrings fallback;

  // --- Slice 1: catalog-backed (20 new keys + retry/cancel reuse) ---
  @override
  String get title => l10n.knowledgeTitle;
  @override
  String get searchHint => l10n.knowledgeSearchHint;
  @override
  String get empty => l10n.knowledgeEmpty;
  @override
  String noResults(String query) => l10n.knowledgeNoResults(query);
  @override
  String get clearSearch => l10n.knowledgeClearSearch;
  @override
  String get loading => l10n.knowledgeLoading;
  @override
  String offline(String time) => l10n.knowledgeOffline(time);
  @override
  String updated(int count) => l10n.knowledgeUpdated(count);
  @override
  String get replaced => l10n.knowledgeReplaced;
  @override
  String get isNew => l10n.knowledgeNew;
  @override
  String uploading(int percent) => l10n.knowledgeUploading(percent);
  @override
  String get uploadFailed => l10n.knowledgeUploadFailed;
  @override
  String get retry => l10n.retry;
  @override
  String get download => l10n.knowledgeDownload;
  @override
  String get copyName => l10n.knowledgeCopyName;
  @override
  String get copyId => l10n.knowledgeCopyId;
  @override
  String get copied => l10n.knowledgeCopied;
  @override
  String get newerVersion => l10n.knowledgeNewerVersion;
  @override
  String get reload => l10n.knowledgeReload;
  @override
  String usage(String used, String total) => l10n.knowledgeUsage(used, total);
  @override
  String get filterAll => l10n.knowledgeFilterAll;
  @override
  String get cancel => l10n.cancel;

  // --- Not yet extracted: bundled ar/en until the next slices ---
  @override
  String get filterMine => fallback.filterMine;
  @override
  String get filterStatus => fallback.filterStatus;
  @override
  String get filterDeliveries => fallback.filterDeliveries;
  @override
  String get filterImages => fallback.filterImages;
  @override
  String get filterLinksNotes => fallback.filterLinksNotes;
  @override
  String get sortNewest => fallback.sortNewest;
  @override
  String get sortName => fallback.sortName;
  @override
  String get sortLargest => fallback.sortLargest;
  @override
  String get sortOldest => fallback.sortOldest;
  @override
  String get showAll => fallback.showAll;
  @override
  String get updatesAvailable => fallback.updatesAvailable;
  @override
  String get noPermission => fallback.noPermission;
  @override
  String get cancelUpload => fallback.cancelUpload;
  @override
  String get removeLocal => fallback.removeLocal;
  @override
  String get tooLargeToPreview => fallback.tooLargeToPreview;
  @override
  String searchResultsCount(int count) => fallback.searchResultsCount(count);
  @override
  String get noNew => fallback.noNew;
  @override
  String get filterEmpty => fallback.filterEmpty;
  @override
  String openExternal(String host) => fallback.openExternal(host);
  @override
  String get view => fallback.view;
  @override
  String get refresh => fallback.refresh;
  @override
  String cachedError(String reason, String time) =>
      fallback.cachedError(reason, time);
  @override
  String get justNow => fallback.justNow;
  @override
  String minutesAgo(int count) => fallback.minutesAgo(count);
  @override
  String hoursAgo(int count) => fallback.hoursAgo(count);
  @override
  String daysAgo(int count) => fallback.daysAgo(count);
  @override
  String get sortBy => fallback.sortBy;
  @override
  String get fileType => fallback.fileType;
  @override
  String get addedOn => fallback.addedOn;
  @override
  String get unavailableHere => fallback.unavailableHere;
  @override
  String get previewUnavailable => fallback.previewUnavailable;
  @override
  String get proSection => fallback.proSection;
  @override
  String get idLabel => fallback.idLabel;
  @override
  String get hashLabel => fallback.hashLabel;
  @override
  String get detailNotFound => fallback.detailNotFound;
  @override
  String get loadMore => fallback.loadMore;
  @override
  String showingCount(int visible, int total) =>
      fallback.showingCount(visible, total);
  @override
  String staleCache(String time) => fallback.staleCache(time);
}
