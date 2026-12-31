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
  String get home => 'الرئيسية';

  @override
  String get agents => 'الوكلاء';

  @override
  String get tasks => 'المهام';

  @override
  String get knowledge => 'المعرفة';

  @override
  String get settings => 'الإعدادات';

  @override
  String get ambassador => 'السفير';

  @override
  String get addAgent => 'إضافة وكيل';

  @override
  String get search => 'بحث';

  @override
  String get save => 'حفظ';

  @override
  String get cancel => 'إلغاء';

  @override
  String get delete => 'حذف';

  @override
  String get edit => 'تعديل';

  @override
  String get done => 'تم';

  @override
  String get back => 'رجوع';

  @override
  String get next => 'التالي';

  @override
  String get loading => 'جارٍ التحميل…';

  @override
  String get errorGeneric => 'حدث خطأ ما';

  @override
  String get emptyState => 'لا شيء هنا بعد';

  @override
  String get retry => 'إعادة المحاولة';

  @override
  String get signIn => 'تسجيل الدخول';

  @override
  String get signOut => 'تسجيل الخروج';

  @override
  String get profile => 'الملف الشخصي';

  @override
  String get notifications => 'الإشعارات';

  @override
  String get language => 'اللغة';

  @override
  String get theme => 'المظهر';

  @override
  String get simpleMode => 'بسيط';

  @override
  String get proMode => 'احترافي';

  @override
  String get statusOnline => 'متصل';

  @override
  String get statusOffline => 'غير متصل';

  @override
  String get statusBusy => 'مشغول';

  @override
  String get waiting => 'في الانتظار';

  @override
  String get connected => 'تم الاتصال';

  @override
  String get disconnected => 'انقطع الاتصال';

  @override
  String get confirm => 'تأكيد';

  @override
  String get close => 'إغلاق';

  @override
  String get help => 'مساعدة';

  @override
  String get about => 'حول';

  @override
  String version(String version) {
    return 'الإصدار $version';
  }

  @override
  String welcomeUser(String name) {
    return 'أهلًا، $name';
  }

  @override
  String taskCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count مهمة',
      two: 'مهمتان',
      one: 'مهمة واحدة',
      zero: 'لا مهام',
      many: '$count مهمة',
      few: '$count مهام',
    );
    return '$_temp0';
  }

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
  String get chatSendFailed => 'تعذر الإرسال';

  @override
  String get chatFailedToOpen => 'رسائل تعذر فتحها';

  @override
  String get chatProEnvelope => 'المغلّف المختوم';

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
  String get activityOverviewHelp => 'ملخص نشاط الفريق. افتحها من قائمة النشاط.';

  @override
  String get activityTimelineHelp => 'كل الأحداث بالترتيب. افتحها من قائمة النشاط.';

  @override
  String get activityMentionsHelp => 'من ذكرك ومتى. افتحها من قائمة النشاط.';

  @override
  String get activityTasksHelp => 'مهامك وحالتها. افتحها من قائمة النشاط.';

  @override
  String get activityApprovalsHelp => 'طلبات تحتاج قرارك. افتحها من قائمة النشاط.';

  @override
  String get activityFilesHelp => 'ملفات تغيرت مؤخرًا. افتحها من قائمة النشاط.';

  @override
  String get activityAgentsHelp => 'حالة كل وكيل. افتحها من قائمة النشاط.';

  @override
  String get activityRunsHelp => 'تشغيلات حديثة ونتائجها. افتحها من قائمة النشاط.';

  @override
  String get activityMessagesHelp => 'رسائل الفريق الأخيرة. افتحها من قائمة النشاط.';

  @override
  String get activityNotificationsHelp => 'تنبيهات تحتاج انتباهك. افتحها من قائمة النشاط.';

  @override
  String get activitySearchHelp => 'ابحث في كل النشاط. افتحها من قائمة النشاط.';

  @override
  String get activitySavedHelp => 'عناصر حفظتها للرجوع. افتحها من قائمة النشاط.';

  @override
  String get activityHelpHelp => 'شرح كل شاشة بلغة بسيطة. افتحها من قائمة النشاط.';

  @override
  String get activityAccessibilityHelp => 'تكبير وتباين وقارئ شاشة. افتحها من قائمة النشاط.';

  @override
  String get activityDiagnosticsHelp => 'صحة النظام بالتفصيل. افتحها من قائمة النشاط.';

  @override
  String get activityAuditLogHelp => 'من فعل ماذا ومتى. افتحها من قائمة النشاط.';

  @override
  String get activityRelayActivityHelp => 'حالة الاتصال والترحيل. افتحها من قائمة النشاط.';

  @override
  String get activityTokenUsageHelp => 'استهلاك كل وكيل. افتحها من قائمة النشاط.';

  @override
  String get activityMergeQueueHelp => 'شرائح تنتظر الدمج. افتحها من قائمة النشاط.';

  @override
  String get activityGatesHelp => 'نتائج بوابات الجودة. افتحها من قائمة النشاط.';

  @override
  String get activityExportsHelp => 'تصدير النشاط والتقارير. افتحها من قائمة النشاط.';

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
      two: 'تم التحديث، 2 بندًا',
      one: 'تم التحديث، 1 بندًا',
      zero: 'تم التحديث، 0 بندًا',
      many: 'تم التحديث، $count بندًا',
      few: 'تم التحديث، $count بندًا',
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
}
