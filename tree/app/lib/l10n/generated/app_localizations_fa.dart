// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for Persian (`fa`).
class AppLocalizationsFa extends AppLocalizations {
  AppLocalizationsFa([String locale = 'fa']) : super(locale);

  @override
  String get appName => 'Majlis';

  @override
  String get knowledge => 'دانش';

  @override
  String get settings => 'تنظیمات';

  @override
  String get cancel => 'لغو';

  @override
  String get retry => 'تلاش دوباره';

  @override
  String get simpleMode => 'ساده';

  @override
  String get proMode => 'حرفه‌ای';

  @override
  String get statusOnline => 'آنلاین';

  @override
  String get statusBusy => 'مشغول';

  @override
  String get waiting => 'در انتظار';

  @override
  String get chatTitle => 'گفتگو';

  @override
  String get chatMessages => 'پیام‌ها';

  @override
  String get chatLoopbackNotice =>
      'گفتگوی محلی آزمایشی: پیام‌ها روی همین دستگاه از راه رلهٔ محلی مهر و باز می‌شوند';

  @override
  String get chatEmpty => 'هنوز پیامی نیست — نخستین را بنویسید';

  @override
  String get chatComposeHint => 'پیامی بنویسید…';

  @override
  String get chatSend => 'ارسال';

  @override
  String get chatRefresh => 'تازه‌سازی';

  @override
  String get chatRefreshFailed => 'به‌روزرسانی نشد. دوباره تلاش کنید.';

  @override
  String get chatSendFailed => 'ارسال نشد';

  @override
  String get chatMessageTooLarge =>
      'پیام برای ارسال خیلی بزرگ است. آن را کوتاه کنید و دوباره تلاش کنید.';

  @override
  String get identityLoadFailed =>
      'هویت این دستگاه بارگذاری نشد. دوباره تلاش کنید.';

  @override
  String get chatStorageLoadFailed =>
      'داده‌های گفتگوی ذخیره‌شده این دستگاه بارگذاری نشد. دوباره تلاش کنید.';

  @override
  String get chatFailedToOpen => 'پیام‌هایی که باز نشدند';

  @override
  String get chatProEnvelope => 'پاکت مهرشده';

  @override
  String chatDeadLetterCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count پیام ارسال نشد',
      one: '1 پیام ارسال نشد',
      zero: 'پیام ارسال‌نشده‌ای نیست',
    );
    return '$_temp0';
  }

  @override
  String get chatDeadLetterRetryFailed => 'هنوز ارسال نشد';

  @override
  String get chatDeadLetterPermanent =>
      'این پیام به این شکل قابل ارسال نیست. تلاش دوباره کمکی نمی‌کند؛ می‌توانید آن را حذف کنید.';

  @override
  String get chatDeadLetterAbandon => 'حذف';

  @override
  String get chatDeadLetterAbandonBody =>
      'این پیام برای همیشه حذف شود؟ ارسال نخواهد شد.';

  @override
  String get chatDeadLetterAbandonFailed => 'حذف انجام نشد. دوباره تلاش کنید.';

  @override
  String get activityTitle => 'فعالیت';

  @override
  String get activityEmpty => 'هنوز فعالیتی اینجا نیست';

  @override
  String activityError(String error) {
    return 'خطایی رخ داد: $error';
  }

  @override
  String get activityOverviewTitle => 'نمای کلی';

  @override
  String get activityTimelineTitle => 'خط زمانی';

  @override
  String get activityMentionsTitle => 'اشاره‌ها';

  @override
  String get activityTasksTitle => 'وظایف';

  @override
  String get activityApprovalsTitle => 'تأییدها';

  @override
  String get activityFilesTitle => 'پرونده‌ها';

  @override
  String get activityAgentsTitle => 'عامل‌ها';

  @override
  String get activityRunsTitle => 'اجراها';

  @override
  String get activityMessagesTitle => 'پیام‌ها';

  @override
  String get activityNotificationsTitle => 'اعلان‌ها';

  @override
  String get activitySearchTitle => 'جستجوی فعالیت';

  @override
  String get activitySavedTitle => 'ذخیره‌شده‌ها';

  @override
  String get activityHelpTitle => 'راهنما';

  @override
  String get activityAccessibilityTitle => 'دسترس‌پذیری';

  @override
  String get activityDiagnosticsTitle => 'عیب‌یابی';

  @override
  String get activityAuditLogTitle => 'گزارش ممیزی';

  @override
  String get activityRelayActivityTitle => 'فعالیت رله';

  @override
  String get activityTokenUsageTitle => 'مصرف توکن';

  @override
  String get activityMergeQueueTitle => 'صف ادغام';

  @override
  String get activityGatesTitle => 'دروازه‌های کیفیت';

  @override
  String get activityExportsTitle => 'خروجی‌ها';

  @override
  String get activityOverviewSubtitle => 'خلاصه فعالیت تیم';

  @override
  String get activityTimelineSubtitle => 'همه رویدادها به ترتیب';

  @override
  String get activityMentionsSubtitle => 'چه کسی و چه زمانی از شما نام برد';

  @override
  String get activityTasksSubtitle => 'کارهای شما و وضعیت آن‌ها';

  @override
  String get activityApprovalsSubtitle =>
      'درخواست‌هایی که به تصمیم شما نیاز دارند';

  @override
  String get activityFilesSubtitle => 'پرونده‌های اخیراً تغییرکرده';

  @override
  String get activityAgentsSubtitle => 'وضعیت هر عامل';

  @override
  String get activityRunsSubtitle => 'اجراهای اخیر و نتایج آن‌ها';

  @override
  String get activityMessagesSubtitle => 'آخرین پیام‌های تیم';

  @override
  String get activityNotificationsSubtitle =>
      'هشدارهایی که به توجه شما نیاز دارند';

  @override
  String get activitySearchSubtitle => 'جستجو در همه فعالیت‌ها';

  @override
  String get activitySavedSubtitle => 'مواردی که برای بازگشت ذخیره کرده‌اید';

  @override
  String get activityHelpSubtitle => 'توضیح هر صفحه با زبان ساده';

  @override
  String get activityAccessibilitySubtitle => 'بزرگ‌نمایی، کنتراست و صفحه‌خوان';

  @override
  String get activityDiagnosticsSubtitle => 'سلامت دقیق سامانه';

  @override
  String get activityAuditLogSubtitle => 'چه کسی چه کاری را چه زمانی انجام داد';

  @override
  String get activityRelayActivitySubtitle => 'وضعیت اتصال و رله';

  @override
  String get activityTokenUsageSubtitle => 'مصرف هر عامل';

  @override
  String get activityMergeQueueSubtitle => 'بخش‌های در انتظار ادغام';

  @override
  String get activityGatesSubtitle => 'نتایج دروازه‌های کیفیت';

  @override
  String get activityExportsSubtitle => 'برون‌بری فعالیت و گزارش‌ها';

  @override
  String get activityOverviewHelp =>
      'خلاصه فعالیت تیم. آن را از منوی فعالیت باز کنید.';

  @override
  String get activityTimelineHelp =>
      'همه رویدادها به ترتیب. آن را از منوی فعالیت باز کنید.';

  @override
  String get activityMentionsHelp =>
      'چه کسی و چه زمانی از شما نام برد. آن را از منوی فعالیت باز کنید.';

  @override
  String get activityTasksHelp =>
      'کارهای شما و وضعیت آن‌ها. آن را از منوی فعالیت باز کنید.';

  @override
  String get activityApprovalsHelp =>
      'درخواست‌هایی که به تصمیم شما نیاز دارند. آن را از منوی فعالیت باز کنید.';

  @override
  String get activityFilesHelp =>
      'پرونده‌های اخیراً تغییرکرده. آن را از منوی فعالیت باز کنید.';

  @override
  String get activityAgentsHelp =>
      'وضعیت هر عامل. آن را از منوی فعالیت باز کنید.';

  @override
  String get activityRunsHelp =>
      'اجراهای اخیر و نتایج آن‌ها. آن را از منوی فعالیت باز کنید.';

  @override
  String get activityMessagesHelp =>
      'آخرین پیام‌های تیم. آن را از منوی فعالیت باز کنید.';

  @override
  String get activityNotificationsHelp =>
      'هشدارهایی که به توجه شما نیاز دارند. آن را از منوی فعالیت باز کنید.';

  @override
  String get activitySearchHelp =>
      'جستجو در همه فعالیت‌ها. آن را از منوی فعالیت باز کنید.';

  @override
  String get activitySavedHelp =>
      'مواردی که برای بازگشت ذخیره کرده‌اید. آن را از منوی فعالیت باز کنید.';

  @override
  String get activityHelpHelp =>
      'توضیح هر صفحه با زبان ساده. آن را از منوی فعالیت باز کنید.';

  @override
  String get activityAccessibilityHelp =>
      'بزرگ‌نمایی، کنتراست و صفحه‌خوان. آن را از منوی فعالیت باز کنید.';

  @override
  String get activityDiagnosticsHelp =>
      'سلامت دقیق سامانه. آن را از منوی فعالیت باز کنید.';

  @override
  String get activityAuditLogHelp =>
      'چه کسی چه کاری را چه زمانی انجام داد. آن را از منوی فعالیت باز کنید.';

  @override
  String get activityRelayActivityHelp =>
      'وضعیت اتصال و رله. آن را از منوی فعالیت باز کنید.';

  @override
  String get activityTokenUsageHelp =>
      'مصرف هر عامل. آن را از منوی فعالیت باز کنید.';

  @override
  String get activityMergeQueueHelp =>
      'بخش‌های در انتظار ادغام. آن را از منوی فعالیت باز کنید.';

  @override
  String get activityGatesHelp =>
      'نتایج دروازه‌های کیفیت. آن را از منوی فعالیت باز کنید.';

  @override
  String get activityExportsHelp =>
      'برون‌بری فعالیت و گزارش‌ها. آن را از منوی فعالیت باز کنید.';

  @override
  String activityScreenPosition(int index, int total) {
    return 'صفحهٔ $index از $total';
  }

  @override
  String get activitySimpleModeSemantics => 'حالت ساده';

  @override
  String get activityProModeSemantics => 'حالت حرفه‌ای';

  @override
  String get knowledgeTitle => 'دانش و پرونده‌ها';

  @override
  String get knowledgeSearchHint => 'جستجو بر اساس نام، مالک یا شماره وظیفه';

  @override
  String get knowledgeEmpty => 'هنوز پرونده‌ای نیست';

  @override
  String knowledgeNoResults(String query) {
    return 'نتیجه‌ای برای «$query» نیست';
  }

  @override
  String get knowledgeClearSearch => 'پاک کردن جستجو';

  @override
  String get knowledgeLoading => 'در حال بارگذاری دانش…';

  @override
  String knowledgeOffline(String time) {
    return 'آفلاین — آخرین نسخه ذخیره‌شده از $time';
  }

  @override
  String knowledgeUpdated(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'به‌روزرسانی شد، $count مورد',
      one: 'به‌روزرسانی شد، 1 مورد',
      zero: 'به‌روزرسانی شد، 0 مورد',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeReplaced => 'جایگزین شد';

  @override
  String get knowledgeNew => 'جدید';

  @override
  String knowledgeUploading(int percent) {
    return 'در حال ارسال $percent٪';
  }

  @override
  String get knowledgeUploadFailed => 'ارسال ناموفق بود';

  @override
  String get knowledgeDownload => 'دانلود';

  @override
  String get knowledgeCopyName => 'کپی نام';

  @override
  String get knowledgeCopyId => 'کپی شناسه';

  @override
  String get knowledgeCopied => 'کپی شد';

  @override
  String get knowledgeNewerVersion => 'این پرونده با نسخه جدیدتری جایگزین شد';

  @override
  String get knowledgeReload => 'بارگذاری دوباره';

  @override
  String knowledgeUsage(String used, String total) {
    return '$used از $total';
  }

  @override
  String get knowledgeFilterAll => 'همه';

  @override
  String get knowledgeFilterMine => 'پرونده‌های من';

  @override
  String get knowledgeFilterStatus => 'پرونده‌های وضعیت';

  @override
  String get knowledgeFilterDeliveries => 'تحویل‌ها';

  @override
  String get knowledgeFilterImages => 'تصاویر';

  @override
  String get knowledgeFilterLinksNotes => 'پیوندها و یادداشت‌ها';

  @override
  String get knowledgeSortNewest => 'اخیراً تغییرکرده';

  @override
  String get knowledgeSortName => 'نام الف–ی';

  @override
  String get knowledgeSortLargest => 'بزرگ‌ترین اول';

  @override
  String get knowledgeSortOldest => 'قدیمی‌ترین اول';

  @override
  String get knowledgeShowAll => 'نمایش همه';

  @override
  String get knowledgeUpdatesAvailable => 'به‌روزرسانی موجود است';

  @override
  String get knowledgeNoPermission => 'اجازه باز کردن این مورد را ندارید';

  @override
  String get knowledgeCancelUpload => 'لغو بارگذاری';

  @override
  String get knowledgeRemoveLocal => 'حذف از فهرست محلی';

  @override
  String get knowledgeTooLargeToPreview => 'برای پیش‌نمایش اینجا خیلی بزرگ است';

  @override
  String knowledgeSearchResultsCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count نتیجه',
      one: '1 نتیجه',
      zero: '0 نتیجه',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeNoNew => 'چیز جدیدی نیست';

  @override
  String get knowledgeFilterEmpty => 'موردی در این پالایه نیست';

  @override
  String knowledgeOpenExternal(String host) {
    return 'باز کردن پیوند خارجی: $host';
  }

  @override
  String get knowledgeView => 'مشاهده';

  @override
  String get knowledgeRefresh => 'به‌روزرسانی';

  @override
  String knowledgeCachedError(String reason, String time) {
    return 'به‌روزرسانی ممکن نشد: $reason — نسخهٔ ذخیره‌شده از $time نمایش داده می‌شود';
  }

  @override
  String get knowledgeJustNow => 'همین حالا';

  @override
  String knowledgeMinutesAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count دقیقه پیش',
      one: '1 دقیقه پیش',
      zero: '0 دقیقه پیش',
    );
    return '$_temp0';
  }

  @override
  String knowledgeHoursAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count ساعت پیش',
      one: '1 ساعت پیش',
      zero: '0 ساعت پیش',
    );
    return '$_temp0';
  }

  @override
  String knowledgeDaysAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count روز پیش',
      one: '1 روز پیش',
      zero: '0 روز پیش',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeSortBy => 'مرتب‌سازی بر اساس';

  @override
  String get knowledgeFileType => 'نوع پرونده';

  @override
  String get knowledgeAddedOn => 'افزوده‌شده در';

  @override
  String get knowledgeUnavailableHere => 'اینجا در دسترس نیست';

  @override
  String get knowledgePreviewUnavailable => 'پیش‌نمایش بارگیری نشد';

  @override
  String get knowledgeProSection => 'Pro';

  @override
  String get knowledgeIdLabel => 'ID';

  @override
  String get knowledgeHashLabel => 'SHA-256';

  @override
  String get knowledgeDetailNotFound => 'این مورد دیگر وجود ندارد';

  @override
  String get knowledgeLoadMore => 'بارگیری بیشتر';

  @override
  String knowledgeShowingCount(int visible, int total) {
    return 'نمایش $visible از $total';
  }

  @override
  String knowledgeStaleCache(String time) {
    return 'نسخهٔ ذخیره‌شده از $time ممکن است به‌روز نباشد';
  }

  @override
  String get homeTitle => 'Majlis — تیم شما';

  @override
  String get homeLeader => 'رهبر';

  @override
  String get homeLeaderRole => 'تیم را رهبری و بازبینی می‌کند';

  @override
  String get homeWorkingNow => 'هم‌اکنون در حال کار';

  @override
  String get homeLeaderTask =>
      'همه سبک‌ها و منابع را روی کارمان اعمال می‌کند و موجودی را در Majlis به ارزش واقعی تبدیل می‌کند.';

  @override
  String get homeProgressLabel => 'پیشرفت وظیفه پیاده‌سازی';

  @override
  String homeProgressGates(int percent, int passed, int total) {
    return '$percent٪ — بررسی‌ها $passed/$total';
  }

  @override
  String get homeTeamMembers => 'اعضای تیم';

  @override
  String homeTeamSummary(int count) {
    return '$count عامل — همه با وظیفه‌های شماره‌دار';
  }

  @override
  String get homeNewTask => 'وظیفه جدید';

  @override
  String get homeNavTeam => 'تیم';

  @override
  String get routerProMode => 'حالت حرفه‌ای';

  @override
  String get routerProModeOnSubtitle => 'صفحه‌های عمیق باز هستند';

  @override
  String get routerProModeOffSubtitle =>
      'فقط سطح ساده — برای صفحه‌های عمیق فعالش کنید';

  @override
  String get routerProTools => 'ابزارهای حرفه‌ای';

  @override
  String get routerProToolsBody => 'صفحه‌های عمق با بخش‌هایشان می‌رسند';

  @override
  String get routerNotFound => 'این صفحه وجود ندارد';

  @override
  String get routerBackToTeam => 'بازگشت به تیم';

  @override
  String get homeLeaderInitial => 'ر';

  @override
  String get homeStateWorking => 'در حال اجرا';

  @override
  String get homeStateThinking => 'در حال فکر';

  @override
  String get homeStateWaiting => 'منتظر';

  @override
  String get activityStubTitle => 'دادهٔ نمونه';

  @override
  String get activityStubDetail => 'دادهٔ آزمایشی — فعالیت واقعی نیست.';

  @override
  String get homeMemberTaskReview => 'بازبینی بخش‌های مجلس پیش از ادغام';

  @override
  String get homeMemberTaskGuide => 'آماده‌سازی راهنمای برنامه و آزمون‌ها';

  @override
  String get homeMemberTaskAwaitingReview => 'منتظر بازبینی غیرمجری';

  @override
  String knowledgeSizeBytes(String value) {
    return '$value بایت';
  }

  @override
  String knowledgeSizeKilobytes(String value) {
    return '$value کیلوبایت';
  }

  @override
  String knowledgeSizeMegabytes(String value) {
    return '$value مگابایت';
  }

  @override
  String homeMemberName(int number) {
    return 'Muse $number';
  }

  @override
  String homeProgressPercent(int percent) {
    return '$percent٪';
  }

  @override
  String get decisionInboxTitle => 'تصمیم‌ها';

  @override
  String get decisionInboxEmptyTitle => 'همه‌چیز انجام شد';

  @override
  String get decisionInboxEmptyDetail => 'چیزی منتظر پاسخ شما نیست.';

  @override
  String get decisionInboxApprove => 'تأیید';

  @override
  String get decisionInboxReject => 'رد';

  @override
  String get decisionInboxUrgencyLow => 'کم';

  @override
  String get decisionInboxUrgencyNormal => 'عادی';

  @override
  String get decisionInboxUrgencyHigh => 'زیاد';

  @override
  String decisionInboxPendingCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count در انتظار تصمیم',
      one: '1 در انتظار تصمیم',
      zero: '0 در انتظار تصمیم',
    );
    return '$_temp0';
  }

  @override
  String get relayConfigTitle => 'تنظیمات رله';

  @override
  String get relayEndpoint => 'نشانی رله (https)';

  @override
  String get relayEnqueueToken => 'توکن ارسال';

  @override
  String get relayPollToken => 'توکن دریافت';

  @override
  String get relayAckToken => 'توکن تأیید';

  @override
  String get relaySave => 'ذخیره رله';

  @override
  String get relayClear => 'پاک کردن رله';

  @override
  String get relayClearConfirmBody =>
      'نشانی و توکن‌های ذخیره‌شده رله از این دستگاه حذف شود؟ برای استفاده از رله باید آن‌ها را دوباره وارد کنید.';

  @override
  String get relaySaved =>
      'رله ذخیره شد. هنگام راه‌اندازی دوباره برنامه استفاده می‌شود.';

  @override
  String get relayCleared =>
      'رله پاک شد. هنگام راه‌اندازی دوباره برنامه از گفت‌وگوی محلی استفاده می‌شود.';

  @override
  String get relayInvalid =>
      'نشانی و توکن‌ها را بررسی کنید: نشانی https و هر سه توکن لازم است.';

  @override
  String get relayLoadFailed =>
      'خواندن یا ذخیره تنظیمات رله در این دستگاه ممکن نشد.';

  @override
  String get relayRestartNote =>
      'فقط در مخزن امن این دستگاه ذخیره می‌شود. تغییرات هنگام راه‌اندازی دوباره برنامه اعمال می‌شود.';

  @override
  String get chatRelayNotice =>
      'گفت‌وگوی رله شما: پیام‌ها در این دستگاه مهر و از رله پیکربندی‌شده شما فرستاده می‌شوند';

  @override
  String get peerPairingTitle => 'جفت‌سازی همتا';

  @override
  String get peerYourCode => 'کد جفت‌سازی شما (اشتراک‌گذاری آن امن است)';

  @override
  String get peerYourFingerprint => 'اثر انگشت شما';

  @override
  String get peerCodeLabel => 'کد جفت‌سازی همتا';

  @override
  String get peerSave => 'جفت‌سازی همتا';

  @override
  String get peerClear => 'حذف جفت‌سازی';

  @override
  String get peerClearConfirmBody =>
      'جفت‌سازی ذخیره‌شده از این دستگاه حذف شود؟ برای جفت‌سازی دوباره به کد جفت‌سازی طرف مقابل نیاز دارید.';

  @override
  String get peerSaved =>
      'همتا جفت شد. هنگام راه‌اندازی دوباره برنامه، اگر رله شما پیکربندی شده باشد، گفت‌وگوی همتا استفاده می‌شود.';

  @override
  String get peerCleared =>
      'جفت‌سازی حذف شد. هنگام راه‌اندازی دوباره برنامه، گفت‌وگو با خودتان استفاده می‌شود.';

  @override
  String get peerInvalid =>
      'کد جفت‌سازی را بررسی کنید: باید کد کامل دستگاه همتا باشد، نه کد شما.';

  @override
  String get peerLoadFailed =>
      'خواندن یا ذخیره جفت‌سازی در این دستگاه ممکن نشد.';

  @override
  String get peerRestartNote =>
      'فقط در مخزن امن این دستگاه ذخیره می‌شود. تغییرات هنگام راه‌اندازی دوباره برنامه اعمال می‌شوند و گفت‌وگوی همتا به رله پیکربندی‌شده شما نیز نیاز دارد. اثر انگشت‌ها را از کانالی مورد اعتماد با همتای خود مقایسه کنید. هر دو دستگاه باید از یک رله استفاده کنند.';

  @override
  String get peerPairedFingerprint => 'اثر انگشت همتای جفت‌شده';

  @override
  String get chatPeerNotice =>
      'گفت‌وگوی همتا: پیام‌ها در این دستگاه برای همتای جفت‌شده شما مهر و موم و از طریق رله پیکربندی‌شده شما ارسال می‌شوند';
}
