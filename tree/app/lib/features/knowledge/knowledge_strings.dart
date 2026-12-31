// UI text comes from the I-03 catalog (spec section 8.6): screens read
// through this interface only, backed by AppLocalizations in all 14
// locales (knowledge_strings_l10n.dart). The former bundled ar/en
// fallback classes are test-only fixtures now (Q26 first slice):
// test/features/knowledge/knowledge_strings_fixtures.dart;
// evidence/check_knowledge.py gates production lib against them.

abstract class KnowledgeStrings {
  String get title;
  String get searchHint;
  String get empty;
  String noResults(String query);
  String get clearSearch;
  String get loading;
  String offline(String time);
  String updated(int count);
  String get replaced;
  String get isNew;
  String uploading(int percent);
  String get uploadFailed;
  String get retry;
  String get download;
  String get copyName;
  String get copyId;
  String get copied;
  String get newerVersion;
  String get reload;
  String usage(String used, String total);
  String get filterAll;
  String get filterMine;
  String get filterStatus;
  String get filterDeliveries;
  String get filterImages;
  String get filterLinksNotes;
  String get sortNewest;
  String get sortName;
  String get sortLargest;
  String get sortOldest;
  String get showAll;
  String get updatesAvailable;
  String get noPermission;
  String get cancelUpload;
  String get removeLocal;
  String get tooLargeToPreview;
  String searchResultsCount(int count);
  String get noNew;
  String get filterEmpty;
  String openExternal(String host);
  String get cancel;
  String get view;
  String get refresh;
  String cachedError(String reason, String time);
  String get justNow;
  String minutesAgo(int count);
  String hoursAgo(int count);
  String daysAgo(int count);
  String get sortBy;
  String get fileType;
  String get addedOn;
  String get unavailableHere;
  String get previewUnavailable;
  String get proSection;
  String get idLabel;
  String get hashLabel;
  String get detailNotFound;
  // Slice 4: pagination footer + stale-cache banner (I-03: add these
  // three keys to the catalog; the checker counts them automatically).
  String get loadMore;
  String showingCount(int visible, int total);
  String staleCache(String time);
  // Size units slice: human file size + raw byte count, catalog-backed
  // in all 14 locales (was hardcoded B/KB/MB in formatBytes).
  String formatSize(int bytes);
  String rawBytes(int bytes);
}

/// Relative time for rows and the composite semantics label (spec 3/6):
/// e.g. Arabic 'قبل ساعتين', English '2 hours ago'.
String formatRelativeTime(KnowledgeStrings s, DateTime time, DateTime now) {
  final diff = now.difference(time);
  if (diff.isNegative || diff.inMinutes < 1) return s.justNow;
  if (diff.inMinutes < 60) return s.minutesAgo(diff.inMinutes);
  if (diff.inHours < 24) return s.hoursAgo(diff.inHours);
  return s.daysAgo(diff.inDays);
}

/// Human size with caller-supplied localized unit formatters; thresholds
/// and one-decimal KB/MB rounding match the former formatBytes exactly.
String formatKnowledgeSize(
  int bytes, {
  required String Function(String value) bytesLabel,
  required String Function(String value) kilobytesLabel,
  required String Function(String value) megabytesLabel,
}) {
  if (bytes < 1024) return bytesLabel('$bytes');
  if (bytes < 1024 * 1024) {
    return kilobytesLabel((bytes / 1024).toStringAsFixed(1));
  }
  return megabytesLabel((bytes / (1024 * 1024)).toStringAsFixed(1));
}

/// Catalog keys: spec section 7 order, then R1-R5 review-fix keys.
const knowledgeStringKeys = <String>[
  'knowledge.title', 'knowledge.searchHint', 'knowledge.empty',
  'knowledge.noResults', 'knowledge.clearSearch', 'knowledge.loading',
  'knowledge.offline', 'knowledge.updated', 'knowledge.replaced',
  'knowledge.new', 'knowledge.uploading', 'knowledge.uploadFailed',
  'knowledge.retry', 'knowledge.download', 'knowledge.copyName',
  'knowledge.copyId', 'knowledge.copied', 'knowledge.newerVersion',
  'knowledge.reload',
  'knowledge.usage', 'knowledge.filterAll', 'knowledge.filterMine',
  'knowledge.filterStatus', 'knowledge.filterDeliveries',
  'knowledge.filterImages', 'knowledge.filterLinksNotes',
  'knowledge.sortNewest', 'knowledge.sortName', 'knowledge.sortLargest',
  'knowledge.sortOldest', 'knowledge.showAll', 'knowledge.updatesAvailable',
  'knowledge.noPermission', 'knowledge.cancelUpload',
  'knowledge.removeLocal', 'knowledge.tooLargeToPreview',
  'knowledge.searchResultsCount', 'knowledge.noNew',
  'knowledge.filterEmpty', 'knowledge.openExternal',
  'knowledge.cancel', 'knowledge.view', 'knowledge.refresh',
  'knowledge.cachedError', 'knowledge.justNow', 'knowledge.minutesAgo',
  'knowledge.hoursAgo', 'knowledge.daysAgo', 'knowledge.sortBy',
  'knowledge.fileType', 'knowledge.addedOn', 'knowledge.unavailableHere',
  'knowledge.previewUnavailable', 'knowledge.proSection',
  'knowledge.idLabel', 'knowledge.hashLabel', 'knowledge.detailNotFound',
  'knowledge.loadMore', 'knowledge.showingCount', 'knowledge.staleCache',
  'knowledge.sizeBytes', 'knowledge.sizeKilobytes', 'knowledge.sizeMegabytes',
];
