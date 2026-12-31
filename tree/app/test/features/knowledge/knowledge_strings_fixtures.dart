// Test-only ar/en KnowledgeStrings fixtures (Q26 first slice,
// 2026-12-31): the bundled fallback classes retired from production
// lib once all 62 members resolved from the 179x14 ARB catalogs.
// Widget/search tests inject these for fixed ar/en text, and
// knowledge_strings_l10n_test uses them as the exact-preservation
// oracle against the ar catalog. Production code must not import
// this file; check_knowledge.py gates that.
import 'package:majlis_app/features/knowledge/knowledge_strings.dart';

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
