// UI text comes from the I-03 catalog (spec section 8.6): screens read
// through this interface only. The bundled ar/en maps are the standalone
// fallback until Leader wires the I-03 catalog at integration (I-00);
// they carry the keys of spec section 7 plus the R1-R5 review-fix keys
// (cancel/view/refresh/cached-error/relative-time and detail labels)
// and the slice-4 pagination/stale-cache keys;
// evidence/check_knowledge.py counts them automatically, no fixed total.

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

class ArabicKnowledgeStrings implements KnowledgeStrings {
  const ArabicKnowledgeStrings();
  @override String get title => 'المعرفة والملفات';
  @override String get searchHint => 'ابحث بالاسم أو المالك أو رقم المهمة';
  @override String get empty => 'لا ملفات بعد';
  @override String noResults(String query) => 'لا نتائج عن «$query»';
  @override String get clearSearch => 'مسح البحث';
  @override String get loading => 'جارٍ تحميل المعرفة…';
  @override String offline(String time) => 'غير متصل — آخر نسخة محفوظة من $time';
  @override String updated(int count) => 'تم التحديث، $count بندًا';
  @override String get replaced => 'مستبدل';
  @override String get isNew => 'جديد';
  @override String uploading(int percent) => 'جارٍ الرفع $percent%';
  @override String get uploadFailed => 'فشل الرفع';
  @override String get retry => 'إعادة المحاولة';
  @override String get download => 'تنزيل';
  @override String get copyName => 'نسخ الاسم';
  @override String get copyId => 'نسخ المعرّف';
  @override String get copied => 'تم النسخ';
  @override String get newerVersion => 'استُبدل هذا الملف بنسخة أحدث';
  @override String get reload => 'إعادة تحميل';
  @override String usage(String used, String total) => '$used من $total';
  @override String get filterAll => 'الكل';
  @override String get filterMine => 'ملفاتي';
  @override String get filterStatus => 'ملفات الحالة';
  @override String get filterDeliveries => 'التسليمات';
  @override String get filterImages => 'الصور';
  @override String get filterLinksNotes => 'الروابط والملاحظات';
  @override String get sortNewest => 'الأحدث تغييرًا';
  @override String get sortName => 'الاسم أ–ي';
  @override String get sortLargest => 'الحجم الأكبر';
  @override String get sortOldest => 'الأقدم';
  @override String get showAll => 'عرض الكل';
  @override String get updatesAvailable => 'توجد تحديثات جديدة';
  @override String get noPermission => 'لا صلاحية لفتح هذا البند';
  @override String get cancelUpload => 'إلغاء الرفع';
  @override String get removeLocal => 'إزالة من القائمة المحلية';
  @override String get tooLargeToPreview => 'ملف ضخم لا يُعاين هنا';
  @override String searchResultsCount(int count) => '$count نتيجة';
  @override String get noNew => 'لا جديد';
  @override String get filterEmpty => 'لا بنود في هذا المرشح';
  @override String openExternal(String host) => 'فتح رابط خارجي: $host';
  @override String get cancel => 'إلغاء';
  @override String get view => 'عرض';
  @override String get refresh => 'تحديث';
  @override String cachedError(String reason, String time) =>
      'تعذر التحديث: $reason — تُعرض نسخة محفوظة من $time';
  @override String get justNow => 'الآن';
  @override String minutesAgo(int count) => count == 1
      ? 'قبل دقيقة'
      : count == 2
          ? 'قبل دقيقتين'
          : count <= 10
              ? 'قبل $count دقائق'
              : 'قبل $count دقيقة';
  @override String hoursAgo(int count) => count == 1
      ? 'قبل ساعة'
      : count == 2
          ? 'قبل ساعتين'
          : count <= 10
              ? 'قبل $count ساعات'
              : 'قبل $count ساعة';
  @override String daysAgo(int count) => count == 1
      ? 'قبل يوم'
      : count == 2
          ? 'قبل يومين'
          : count <= 10
              ? 'قبل $count أيام'
              : 'قبل $count يومًا';
  @override String get sortBy => 'ترتيب حسب';
  @override String get fileType => 'نوع الملف';
  @override String get addedOn => 'أُضيف في';
  @override String get unavailableHere => 'غير متاح هنا';
  @override String get previewUnavailable => 'تعذر تحميل المعاينة';
  @override String get proSection => 'Pro';
  @override String get idLabel => 'ID';
  @override String get hashLabel => 'SHA-256';
  @override String get detailNotFound => 'هذا البند لم يعد موجودًا';
  @override String get loadMore => 'عرض المزيد';
  @override String showingCount(int visible, int total) =>
      'يُعرض $visible من $total';
  @override String staleCache(String time) =>
      'نسخة محفوظة قديمة من $time — قد لا تكون الأحدث';
  @override String formatSize(int bytes) => formatKnowledgeSize(bytes,
      bytesLabel: (v) => '$v بايت',
      kilobytesLabel: (v) => '$v كيلوبايت',
      megabytesLabel: (v) => '$v ميجابايت');
  @override String rawBytes(int bytes) => '$bytes بايت';
}

class EnglishKnowledgeStrings implements KnowledgeStrings {
  const EnglishKnowledgeStrings();
  @override String get title => 'Knowledge & files';
  @override String get searchHint => 'Search by name, owner, or task number';
  @override String get empty => 'No files yet';
  @override String noResults(String query) => 'No results for "$query"';
  @override String get clearSearch => 'Clear search';
  @override String get loading => 'Loading knowledge…';
  @override String offline(String time) => 'Offline — last saved copy from $time';
  @override String updated(int count) => 'Updated, $count items';
  @override String get replaced => 'Replaced';
  @override String get isNew => 'New';
  @override String uploading(int percent) => 'Uploading $percent%';
  @override String get uploadFailed => 'Upload failed';
  @override String get retry => 'Retry';
  @override String get download => 'Download';
  @override String get copyName => 'Copy name';
  @override String get copyId => 'Copy ID';
  @override String get copied => 'Copied';
  @override String get newerVersion => 'This file was replaced by a newer version';
  @override String get reload => 'Reload';
  @override String usage(String used, String total) => '$used of $total';
  @override String get filterAll => 'All';
  @override String get filterMine => 'My files';
  @override String get filterStatus => 'Status files';
  @override String get filterDeliveries => 'Deliveries';
  @override String get filterImages => 'Images';
  @override String get filterLinksNotes => 'Links & notes';
  @override String get sortNewest => 'Recently changed';
  @override String get sortName => 'Name A–Z';
  @override String get sortLargest => 'Largest first';
  @override String get sortOldest => 'Oldest first';
  @override String get showAll => 'Show all';
  @override String get updatesAvailable => 'Updates available';
  @override String get noPermission => 'No permission to open this item';
  @override String get cancelUpload => 'Cancel upload';
  @override String get removeLocal => 'Remove from local list';
  @override String get tooLargeToPreview => 'Too large to preview here';
  @override String searchResultsCount(int count) => '$count results';
  @override String get noNew => 'Nothing new';
  @override String get filterEmpty => 'No items in this filter';
  @override String openExternal(String host) => 'Open external link: $host';
  @override String get cancel => 'Cancel';
  @override String get view => 'View';
  @override String get refresh => 'Refresh';
  @override String cachedError(String reason, String time) =>
      'Could not refresh: $reason — showing saved copy from $time';
  @override String get justNow => 'Just now';
  @override String minutesAgo(int count) =>
      count == 1 ? '1 minute ago' : '$count minutes ago';
  @override String hoursAgo(int count) =>
      count == 1 ? '1 hour ago' : '$count hours ago';
  @override String daysAgo(int count) =>
      count == 1 ? '1 day ago' : '$count days ago';
  @override String get sortBy => 'Sort by';
  @override String get fileType => 'File type';
  @override String get addedOn => 'Added on';
  @override String get unavailableHere => 'Not available here';
  @override String get previewUnavailable => 'Preview could not load';
  @override String get proSection => 'Pro';
  @override String get idLabel => 'ID';
  @override String get hashLabel => 'SHA-256';
  @override String get detailNotFound => 'This item no longer exists';
  @override String get loadMore => 'Load more';
  @override String showingCount(int visible, int total) =>
      'Showing $visible of $total';
  @override String staleCache(String time) =>
      'Saved copy from $time may be out of date';
  @override String formatSize(int bytes) => formatKnowledgeSize(bytes,
      bytesLabel: (v) => '$v B',
      kilobytesLabel: (v) => '$v KB',
      megabytesLabel: (v) => '$v MB');
  @override String rawBytes(int bytes) => '$bytes B';
}
