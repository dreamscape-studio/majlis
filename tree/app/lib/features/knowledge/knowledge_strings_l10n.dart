import '../../l10n/generated/app_localizations.dart';
import 'knowledge_strings.dart';

/// Knowledge strings backed by the ARB catalogs (slices 1-3 plus the
/// size-units slice of the knowledge_strings extraction, 2026-12-31):
/// all 60 members plus
/// retry/cancel — which reuse the existing catalog keys — resolve
/// from [AppLocalizations] in all 14 locales, no locale falls back;
/// screens keep reading through [KnowledgeStrings] unchanged.
class AppLocalizationsKnowledgeStrings implements KnowledgeStrings {
  AppLocalizationsKnowledgeStrings(this.l10n, {KnowledgeStrings? fallback})
      : fallback = fallback ??
            (l10n.localeName.startsWith('ar')
                ? const ArabicKnowledgeStrings()
                : const EnglishKnowledgeStrings());

  final AppLocalizations l10n;

  /// Retained for constructor compatibility; no member delegates to it
  /// since slice 3 completed the extraction.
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

  // --- Slice 2: catalog-backed (20 new keys) ---
  @override
  String get filterMine => l10n.knowledgeFilterMine;
  @override
  String get filterStatus => l10n.knowledgeFilterStatus;
  @override
  String get filterDeliveries => l10n.knowledgeFilterDeliveries;
  @override
  String get filterImages => l10n.knowledgeFilterImages;
  @override
  String get filterLinksNotes => l10n.knowledgeFilterLinksNotes;
  @override
  String get sortNewest => l10n.knowledgeSortNewest;
  @override
  String get sortName => l10n.knowledgeSortName;
  @override
  String get sortLargest => l10n.knowledgeSortLargest;
  @override
  String get sortOldest => l10n.knowledgeSortOldest;
  @override
  String get showAll => l10n.knowledgeShowAll;
  @override
  String get updatesAvailable => l10n.knowledgeUpdatesAvailable;
  @override
  String get noPermission => l10n.knowledgeNoPermission;
  @override
  String get cancelUpload => l10n.knowledgeCancelUpload;
  @override
  String get removeLocal => l10n.knowledgeRemoveLocal;
  @override
  String get tooLargeToPreview => l10n.knowledgeTooLargeToPreview;
  @override
  String searchResultsCount(int count) =>
      l10n.knowledgeSearchResultsCount(count);
  @override
  String get noNew => l10n.knowledgeNoNew;
  @override
  String get filterEmpty => l10n.knowledgeFilterEmpty;
  @override
  String openExternal(String host) => l10n.knowledgeOpenExternal(host);
  @override
  String get view => l10n.knowledgeView;
  // --- Slice 3: catalog-backed (18 new keys, extraction complete) ---
  @override
  String get refresh => l10n.knowledgeRefresh;
  @override
  String cachedError(String reason, String time) =>
      l10n.knowledgeCachedError(reason, time);
  @override
  String get justNow => l10n.knowledgeJustNow;
  @override
  String minutesAgo(int count) => l10n.knowledgeMinutesAgo(count);
  @override
  String hoursAgo(int count) => l10n.knowledgeHoursAgo(count);
  @override
  String daysAgo(int count) => l10n.knowledgeDaysAgo(count);
  @override
  String get sortBy => l10n.knowledgeSortBy;
  @override
  String get fileType => l10n.knowledgeFileType;
  @override
  String get addedOn => l10n.knowledgeAddedOn;
  @override
  String get unavailableHere => l10n.knowledgeUnavailableHere;
  @override
  String get previewUnavailable => l10n.knowledgePreviewUnavailable;
  @override
  String get proSection => l10n.knowledgeProSection;
  @override
  String get idLabel => l10n.knowledgeIdLabel;
  @override
  String get hashLabel => l10n.knowledgeHashLabel;
  @override
  String get detailNotFound => l10n.knowledgeDetailNotFound;
  @override
  String get loadMore => l10n.knowledgeLoadMore;
  @override
  String showingCount(int visible, int total) =>
      l10n.knowledgeShowingCount(visible, total);
  @override
  String staleCache(String time) => l10n.knowledgeStaleCache(time);
  // --- Size units slice: catalog-backed (3 new keys) ---
  @override
  String formatSize(int bytes) => formatKnowledgeSize(bytes,
      bytesLabel: l10n.knowledgeSizeBytes,
      kilobytesLabel: l10n.knowledgeSizeKilobytes,
      megabytesLabel: l10n.knowledgeSizeMegabytes);
  @override
  String rawBytes(int bytes) => l10n.knowledgeSizeBytes('$bytes');
}
