// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for Arabic (`ar`).
class AppLocalizationsAr extends AppLocalizations {
  AppLocalizationsAr([String locale = 'ar']) : super(locale);

  @override
  String get appName => 'مجلس';

  @override
  String get knowledge => 'المعرفة';

  @override
  String get settings => 'الإعدادات';

  @override
  String get cancel => 'إلغاء';

  @override
  String get retry => 'إعادة المحاولة';

  @override
  String get simpleMode => 'بسيط';

  @override
  String get proMode => 'احترافي';

  @override
  String get statusOnline => 'متصل';

  @override
  String get statusBusy => 'مشغول';

  @override
  String get waiting => 'في الانتظار';

  @override
  String get chatTitle => 'المحادثة';

  @override
  String get chatMessages => 'الرسائل';

  @override
  String get chatLoopbackNotice =>
      'محادثة محلية تجريبية: الرسالة تُختم وتُفتح على هذا الجهاز عبر المرحّل المحلي';

  @override
  String get chatEmpty => 'لا رسائل بعد — اكتب أول رسالة';

  @override
  String get chatComposeHint => 'اكتب رسالة…';

  @override
  String get chatSend => 'إرسال';

  @override
  String get chatRefresh => 'تحديث';

  @override
  String get chatRefreshFailed => 'تعذر التحديث. حاول مرة أخرى.';

  @override
  String get chatSendFailed => 'تعذر الإرسال';

  @override
  String get chatMessageTooLarge =>
      'الرسالة كبيرة جدا على الإرسال. اختصرها وحاول مرة أخرى.';

  @override
  String get identityLoadFailed => 'تعذر تحميل هوية هذا الجهاز. حاول مرة أخرى.';

  @override
  String get chatStorageLoadFailed =>
      'تعذر تحميل بيانات المحادثة المحفوظة على هذا الجهاز. حاول مرة أخرى.';

  @override
  String get chatFailedToOpen => 'رسائل تعذر فتحها';

  @override
  String get chatProEnvelope => 'المغلّف المختوم';

  @override
  String chatDeadLetterCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count رسالة تعذر إرسالها',
      many: '$count رسالة تعذر إرسالها',
      few: '$count رسائل تعذر إرسالها',
      two: 'رسالتان تعذر إرسالهما',
      one: 'رسالة واحدة تعذر إرسالها',
      zero: 'لا رسائل تعذر إرسالها',
    );
    return '$_temp0';
  }

  @override
  String get chatDeadLetterRetryFailed => 'ما زال تعذر الإرسال';

  @override
  String get chatDeadLetterPermanent =>
      'لا يمكن إرسال هذه الرسالة كما هي. إعادة المحاولة لن تفيد؛ يمكنك حذفها.';

  @override
  String get chatDeadLetterAbandon => 'حذف';

  @override
  String get chatDeadLetterAbandonBody =>
      'حذف هذه الرسالة نهائيًا؟ لن يتم إرسالها.';

  @override
  String get chatDeadLetterAbandonFailed => 'تعذر الحذف. حاول مرة أخرى.';

  @override
  String get activityTitle => 'النشاط';

  @override
  String get activityEmpty => 'لسا مفيش نشاط هنا';

  @override
  String activityError(String error) {
    return 'حصل خطأ: $error';
  }

  @override
  String get activityOverviewTitle => 'نظرة عامة';

  @override
  String get activityTimelineTitle => 'الخط الزمني';

  @override
  String get activityMentionsTitle => 'الإشارات';

  @override
  String get activityTasksTitle => 'المهام';

  @override
  String get activityApprovalsTitle => 'الموافقات';

  @override
  String get activityFilesTitle => 'الملفات';

  @override
  String get activityAgentsTitle => 'الوكلاء';

  @override
  String get activityRunsTitle => 'التشغيلات';

  @override
  String get activityMessagesTitle => 'الرسائل';

  @override
  String get activityNotificationsTitle => 'الإشعارات';

  @override
  String get activitySearchTitle => 'بحث النشاط';

  @override
  String get activitySavedTitle => 'المحفوظات';

  @override
  String get activityHelpTitle => 'المساعدة';

  @override
  String get activityAccessibilityTitle => 'إمكانية الوصول';

  @override
  String get activityDiagnosticsTitle => 'التشخيصات';

  @override
  String get activityAuditLogTitle => 'سجل التدقيق';

  @override
  String get activityRelayActivityTitle => 'نشاط المرحل';

  @override
  String get activityTokenUsageTitle => 'استهلاك الرموز';

  @override
  String get activityMergeQueueTitle => 'قائمة الدمج';

  @override
  String get activityGatesTitle => 'البوابات';

  @override
  String get activityExportsTitle => 'التصدير';

  @override
  String get activityOverviewSubtitle => 'ملخص نشاط الفريق';

  @override
  String get activityTimelineSubtitle => 'كل الأحداث بالترتيب';

  @override
  String get activityMentionsSubtitle => 'من ذكرك ومتى';

  @override
  String get activityTasksSubtitle => 'مهامك وحالتها';

  @override
  String get activityApprovalsSubtitle => 'طلبات تحتاج قرارك';

  @override
  String get activityFilesSubtitle => 'ملفات تغيرت مؤخرًا';

  @override
  String get activityAgentsSubtitle => 'حالة كل وكيل';

  @override
  String get activityRunsSubtitle => 'تشغيلات حديثة ونتائجها';

  @override
  String get activityMessagesSubtitle => 'رسائل الفريق الأخيرة';

  @override
  String get activityNotificationsSubtitle => 'تنبيهات تحتاج انتباهك';

  @override
  String get activitySearchSubtitle => 'ابحث في كل النشاط';

  @override
  String get activitySavedSubtitle => 'عناصر حفظتها للرجوع';

  @override
  String get activityHelpSubtitle => 'شرح كل شاشة بلغة بسيطة';

  @override
  String get activityAccessibilitySubtitle => 'تكبير وتباين وقارئ شاشة';

  @override
  String get activityDiagnosticsSubtitle => 'صحة النظام بالتفصيل';

  @override
  String get activityAuditLogSubtitle => 'من فعل ماذا ومتى';

  @override
  String get activityRelayActivitySubtitle => 'حالة الاتصال والترحيل';

  @override
  String get activityTokenUsageSubtitle => 'استهلاك كل وكيل';

  @override
  String get activityMergeQueueSubtitle => 'شرائح تنتظر الدمج';

  @override
  String get activityGatesSubtitle => 'نتائج بوابات الجودة';

  @override
  String get activityExportsSubtitle => 'تصدير النشاط والتقارير';

  @override
  String get activityOverviewHelp =>
      'ملخص نشاط الفريق. افتحها من قائمة النشاط.';

  @override
  String get activityTimelineHelp =>
      'كل الأحداث بالترتيب. افتحها من قائمة النشاط.';

  @override
  String get activityMentionsHelp => 'من ذكرك ومتى. افتحها من قائمة النشاط.';

  @override
  String get activityTasksHelp => 'مهامك وحالتها. افتحها من قائمة النشاط.';

  @override
  String get activityApprovalsHelp =>
      'طلبات تحتاج قرارك. افتحها من قائمة النشاط.';

  @override
  String get activityFilesHelp => 'ملفات تغيرت مؤخرًا. افتحها من قائمة النشاط.';

  @override
  String get activityAgentsHelp => 'حالة كل وكيل. افتحها من قائمة النشاط.';

  @override
  String get activityRunsHelp =>
      'تشغيلات حديثة ونتائجها. افتحها من قائمة النشاط.';

  @override
  String get activityMessagesHelp =>
      'رسائل الفريق الأخيرة. افتحها من قائمة النشاط.';

  @override
  String get activityNotificationsHelp =>
      'تنبيهات تحتاج انتباهك. افتحها من قائمة النشاط.';

  @override
  String get activitySearchHelp => 'ابحث في كل النشاط. افتحها من قائمة النشاط.';

  @override
  String get activitySavedHelp =>
      'عناصر حفظتها للرجوع. افتحها من قائمة النشاط.';

  @override
  String get activityHelpHelp =>
      'شرح كل شاشة بلغة بسيطة. افتحها من قائمة النشاط.';

  @override
  String get activityAccessibilityHelp =>
      'تكبير وتباين وقارئ شاشة. افتحها من قائمة النشاط.';

  @override
  String get activityDiagnosticsHelp =>
      'صحة النظام بالتفصيل. افتحها من قائمة النشاط.';

  @override
  String get activityAuditLogHelp =>
      'من فعل ماذا ومتى. افتحها من قائمة النشاط.';

  @override
  String get activityRelayActivityHelp =>
      'حالة الاتصال والترحيل. افتحها من قائمة النشاط.';

  @override
  String get activityTokenUsageHelp =>
      'استهلاك كل وكيل. افتحها من قائمة النشاط.';

  @override
  String get activityMergeQueueHelp =>
      'شرائح تنتظر الدمج. افتحها من قائمة النشاط.';

  @override
  String get activityGatesHelp =>
      'نتائج بوابات الجودة. افتحها من قائمة النشاط.';

  @override
  String get activityExportsHelp =>
      'تصدير النشاط والتقارير. افتحها من قائمة النشاط.';

  @override
  String activityScreenPosition(int index, int total) {
    return 'شاشة $index من $total';
  }

  @override
  String get activitySimpleModeSemantics => 'وضع بسيط';

  @override
  String get activityProModeSemantics => 'وضع محترفين';

  @override
  String get knowledgeTitle => 'المعرفة والملفات';

  @override
  String get knowledgeSearchHint => 'ابحث بالاسم أو المالك أو رقم المهمة';

  @override
  String get knowledgeEmpty => 'لا ملفات بعد';

  @override
  String knowledgeNoResults(String query) {
    return 'لا نتائج عن «$query»';
  }

  @override
  String get knowledgeClearSearch => 'مسح البحث';

  @override
  String get knowledgeLoading => 'جارٍ تحميل المعرفة…';

  @override
  String knowledgeOffline(String time) {
    return 'غير متصل — آخر نسخة محفوظة من $time';
  }

  @override
  String knowledgeUpdated(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'تم التحديث، $count بندًا',
      many: 'تم التحديث، $count بندًا',
      few: 'تم التحديث، $count بندًا',
      two: 'تم التحديث، 2 بندًا',
      one: 'تم التحديث، 1 بندًا',
      zero: 'تم التحديث، 0 بندًا',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeReplaced => 'مستبدل';

  @override
  String get knowledgeNew => 'جديد';

  @override
  String knowledgeUploading(int percent) {
    return 'جارٍ الرفع $percent%';
  }

  @override
  String get knowledgeUploadFailed => 'فشل الرفع';

  @override
  String get knowledgeDownload => 'تنزيل';

  @override
  String get knowledgeCopyName => 'نسخ الاسم';

  @override
  String get knowledgeCopyId => 'نسخ المعرّف';

  @override
  String get knowledgeCopied => 'تم النسخ';

  @override
  String get knowledgeNewerVersion => 'استُبدل هذا الملف بنسخة أحدث';

  @override
  String get knowledgeReload => 'إعادة تحميل';

  @override
  String knowledgeUsage(String used, String total) {
    return '$used من $total';
  }

  @override
  String get knowledgeFilterAll => 'الكل';

  @override
  String get knowledgeFilterMine => 'ملفاتي';

  @override
  String get knowledgeFilterStatus => 'ملفات الحالة';

  @override
  String get knowledgeFilterDeliveries => 'التسليمات';

  @override
  String get knowledgeFilterImages => 'الصور';

  @override
  String get knowledgeFilterLinksNotes => 'الروابط والملاحظات';

  @override
  String get knowledgeSortNewest => 'الأحدث تغييرًا';

  @override
  String get knowledgeSortName => 'الاسم أ–ي';

  @override
  String get knowledgeSortLargest => 'الحجم الأكبر';

  @override
  String get knowledgeSortOldest => 'الأقدم';

  @override
  String get knowledgeShowAll => 'عرض الكل';

  @override
  String get knowledgeUpdatesAvailable => 'توجد تحديثات جديدة';

  @override
  String get knowledgeNoPermission => 'لا صلاحية لفتح هذا البند';

  @override
  String get knowledgeCancelUpload => 'إلغاء الرفع';

  @override
  String get knowledgeRemoveLocal => 'إزالة من القائمة المحلية';

  @override
  String get knowledgeTooLargeToPreview => 'ملف ضخم لا يُعاين هنا';

  @override
  String knowledgeSearchResultsCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count نتيجة',
      many: '$count نتيجة',
      few: '$count نتيجة',
      two: '2 نتيجة',
      one: '1 نتيجة',
      zero: '0 نتيجة',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeNoNew => 'لا جديد';

  @override
  String get knowledgeFilterEmpty => 'لا بنود في هذا المرشح';

  @override
  String knowledgeOpenExternal(String host) {
    return 'فتح رابط خارجي: $host';
  }

  @override
  String get knowledgeView => 'عرض';

  @override
  String get knowledgeRefresh => 'تحديث';

  @override
  String knowledgeCachedError(String reason, String time) {
    return 'تعذر التحديث: $reason — تُعرض نسخة محفوظة من $time';
  }

  @override
  String get knowledgeJustNow => 'الآن';

  @override
  String knowledgeMinutesAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'قبل $count دقيقة',
      many: 'قبل $count دقيقة',
      few: 'قبل $count دقائق',
      two: 'قبل دقيقتين',
      one: 'قبل دقيقة',
      zero: 'قبل $count دقائق',
    );
    return '$_temp0';
  }

  @override
  String knowledgeHoursAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'قبل $count ساعة',
      many: 'قبل $count ساعة',
      few: 'قبل $count ساعات',
      two: 'قبل ساعتين',
      one: 'قبل ساعة',
      zero: 'قبل $count ساعات',
    );
    return '$_temp0';
  }

  @override
  String knowledgeDaysAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'قبل $count يومًا',
      many: 'قبل $count يومًا',
      few: 'قبل $count أيام',
      two: 'قبل يومين',
      one: 'قبل يوم',
      zero: 'قبل $count أيام',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeSortBy => 'ترتيب حسب';

  @override
  String get knowledgeFileType => 'نوع الملف';

  @override
  String get knowledgeAddedOn => 'أُضيف في';

  @override
  String get knowledgeUnavailableHere => 'غير متاح هنا';

  @override
  String get knowledgePreviewUnavailable => 'تعذر تحميل المعاينة';

  @override
  String get knowledgeProSection => 'Pro';

  @override
  String get knowledgeIdLabel => 'ID';

  @override
  String get knowledgeHashLabel => 'SHA-256';

  @override
  String get knowledgeDetailNotFound => 'هذا البند لم يعد موجودًا';

  @override
  String get knowledgeLoadMore => 'عرض المزيد';

  @override
  String knowledgeShowingCount(int visible, int total) {
    return 'يُعرض $visible من $total';
  }

  @override
  String knowledgeStaleCache(String time) {
    return 'نسخة محفوظة قديمة من $time — قد لا تكون الأحدث';
  }

  @override
  String get homeTitle => 'مجلس — فريقك';

  @override
  String get homeLeader => 'القائد';

  @override
  String get homeLeaderRole => 'يقود الفريق ويراجع';

  @override
  String get homeWorkingNow => 'شغال الآن';

  @override
  String get homeLeaderTask =>
      'بيطبق كل الاستايلات والمصادر على شغلنا، وبيحوّل المخزون لفايدة فعلية في مجلس.';

  @override
  String get homeProgressLabel => 'تقدم مهمة التطبيق';

  @override
  String homeProgressGates(int percent, int passed, int total) {
    return '$percent% — بوابات $passed/$total';
  }

  @override
  String get homeTeamMembers => 'أعضاء الفريق';

  @override
  String homeTeamSummary(int count) {
    return '$count وكيل — الكل بمهام مرقمة';
  }

  @override
  String get homeNewTask => 'مهمة جديدة';

  @override
  String get homeNavTeam => 'الفريق';

  @override
  String get routerProMode => 'وضع المحترفين';

  @override
  String get routerProModeOnSubtitle => 'الشاشات العميقة مفتوحة';

  @override
  String get routerProModeOffSubtitle =>
      'السطح البسيط فقط — فعّله للشاشات العميقة';

  @override
  String get routerProTools => 'أدوات المحترفين';

  @override
  String get routerProToolsBody => 'شاشات العمق تصل مع شرائحها';

  @override
  String get routerNotFound => 'الصفحة دي مش موجودة';

  @override
  String get routerBackToTeam => 'رجوع للفريق';

  @override
  String get homeLeaderInitial => 'ق';

  @override
  String get homeStateWorking => 'بينفذ';

  @override
  String get homeStateThinking => 'بيفكر';

  @override
  String get homeStateWaiting => 'منتظر';

  @override
  String get activityStubTitle => 'بيانات تجريبية';

  @override
  String get activityStubDetail => 'بيانات تجريبية — ليست نشاطًا حقيقيًا.';

  @override
  String get homeMemberTaskReview => 'مراجعة شرائح مجلس قبل الدمج';

  @override
  String get homeMemberTaskGuide => 'بيجهز دليل التطبيق والاختبارات';

  @override
  String get homeMemberTaskAwaitingReview => 'منتظر مراجعة غير المنفذ';

  @override
  String knowledgeSizeBytes(String value) {
    return '$value بايت';
  }

  @override
  String knowledgeSizeKilobytes(String value) {
    return '$value كيلوبايت';
  }

  @override
  String knowledgeSizeMegabytes(String value) {
    return '$value ميجابايت';
  }

  @override
  String homeMemberName(int number) {
    return 'Muse $number';
  }

  @override
  String homeProgressPercent(int percent) {
    return '$percent%';
  }

  @override
  String get decisionInboxTitle => 'القرارات';

  @override
  String get decisionInboxEmptyTitle => 'كل شيء منجز';

  @override
  String get decisionInboxEmptyDetail => 'لا توجد قرارات تنتظر ردك الآن.';

  @override
  String get decisionInboxApprove => 'موافقة';

  @override
  String get decisionInboxReject => 'رفض';

  @override
  String get decisionInboxUrgencyLow => 'منخفضة';

  @override
  String get decisionInboxUrgencyNormal => 'عادية';

  @override
  String get decisionInboxUrgencyHigh => 'عالية';

  @override
  String decisionInboxPendingCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count بانتظار القرار',
      many: '$count بانتظار القرار',
      few: '$count بانتظار القرار',
      two: '2 بانتظار القرار',
      one: '1 بانتظار القرار',
      zero: '0 بانتظار القرار',
    );
    return '$_temp0';
  }

  @override
  String get relayConfigTitle => 'إعدادات المرحّل';

  @override
  String get relayEndpoint => 'عنوان المرحّل (https)';

  @override
  String get relayEnqueueToken => 'رمز الإرسال';

  @override
  String get relayPollToken => 'رمز الاستلام';

  @override
  String get relayAckToken => 'رمز التأكيد';

  @override
  String get relaySave => 'حفظ المرحّل';

  @override
  String get relayClear => 'مسح المرحّل';

  @override
  String get relayClearConfirmBody =>
      'حذف عنوان المرحّل والرموز المخزنة من هذا الجهاز؟ ستحتاج إلى إدخالها مرة أخرى لاستخدام مرحّل.';

  @override
  String get relaySaved => 'تم حفظ المرحّل. سيُستخدم عند إعادة تشغيل التطبيق.';

  @override
  String get relayCleared =>
      'تم مسح المرحّل. ستُستخدم المحادثة المحلية عند إعادة تشغيل التطبيق.';

  @override
  String get relayInvalid =>
      'تحقق من العنوان والرموز: يلزم عنوان https والرموز الثلاثة كلها.';

  @override
  String get relayLoadFailed =>
      'تعذّرت قراءة إعدادات المرحّل أو حفظها على هذا الجهاز.';

  @override
  String get relayRestartNote =>
      'يُحفظ فقط في مخزن هذا الجهاز الآمن. تُطبق التغييرات عند إعادة تشغيل التطبيق.';

  @override
  String get chatRelayNotice =>
      'محادثة المرحّل الخاصة بك: تُختم الرسائل على هذا الجهاز وتُرسل عبر مرحّلك المُعدّ';

  @override
  String get peerPairingTitle => 'اقتران الطرف الآخر';

  @override
  String get peerYourCode => 'رمز الاقتران الخاص بك (آمن للمشاركة)';

  @override
  String get peerYourFingerprint => 'بصمتك';

  @override
  String get peerCodeLabel => 'رمز اقتران الطرف الآخر';

  @override
  String get peerSave => 'اقتران الطرف الآخر';

  @override
  String get peerClear => 'إزالة الاقتران';

  @override
  String get peerClearConfirmBody =>
      'حذف الاقتران المخزن من هذا الجهاز؟ ستحتاج إلى رمز اقتران الطرف الآخر مرة أخرى للاقتران.';

  @override
  String get peerSaved =>
      'تم الاقتران. عند إعادة تشغيل التطبيق، ستُستخدم محادثة الطرف الآخر إذا كان مرحّلك مُعدًّا.';

  @override
  String get peerCleared =>
      'أُزيل الاقتران. ستُستخدم المحادثة الذاتية عند إعادة تشغيل التطبيق.';

  @override
  String get peerInvalid =>
      'تحقق من رمز الاقتران: يجب أن يكون الرمز الكامل من جهاز الطرف الآخر، لا رمزك أنت.';

  @override
  String get peerLoadFailed => 'تعذّرت قراءة الاقتران أو حفظه على هذا الجهاز.';

  @override
  String get peerRestartNote =>
      'يُحفظ فقط في مخزن هذا الجهاز الآمن. تُطبق التغييرات عند إعادة تشغيل التطبيق، وتحتاج محادثة الطرف الآخر أيضًا إلى مرحّلك المُعدّ. قارن البصمات مع الطرف الآخر عبر قناة تثق بها. يجب أن يستخدم الجهازان المرحّل نفسه.';

  @override
  String get peerPairedFingerprint => 'بصمة الطرف الآخر المقترن';

  @override
  String get chatPeerNotice =>
      'محادثة الطرف الآخر: تُختم الرسائل على هذا الجهاز للطرف الآخر المقترن وتُرسل عبر مرحّلك المُعدّ';
}
