// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for Urdu (`ur`).
class AppLocalizationsUr extends AppLocalizations {
  AppLocalizationsUr([String locale = 'ur']) : super(locale);

  @override
  String get appName => 'Majlis';

  @override
  String get knowledge => 'علم';

  @override
  String get settings => 'ترتیبات';

  @override
  String get cancel => 'منسوخ کریں';

  @override
  String get retry => 'دوبارہ کوشش کریں';

  @override
  String get simpleMode => 'سادہ';

  @override
  String get proMode => 'پرو';

  @override
  String get statusOnline => 'آن لائن';

  @override
  String get statusBusy => 'مصروف';

  @override
  String get waiting => 'انتظار';

  @override
  String get chatTitle => 'گفتگو';

  @override
  String get chatMessages => 'پیغامات';

  @override
  String get chatLoopbackNotice =>
      'مقامی لوپ بیک گفتگو: پیغامات اسی آلے پر مقامی ریلے کے ذریعے مہر بند اور کھولے جاتے ہیں';

  @override
  String get chatEmpty => 'ابھی کوئی پیغام نہیں — پہلا لکھیں';

  @override
  String get chatComposeHint => 'پیغام لکھیں…';

  @override
  String get chatSend => 'بھیجیں';

  @override
  String get chatRefresh => 'تازہ کریں';

  @override
  String get chatRefreshFailed => 'تازہ کاری نہیں ہو سکی۔ دوبارہ کوشش کریں۔';

  @override
  String get chatSendFailed => 'بھیجا نہیں جا سکا';

  @override
  String get chatMessageTooLarge =>
      'پیغام بھیجنے کے لیے بہت بڑا ہے۔ اسے مختصر کر کے دوبارہ کوشش کریں۔';

  @override
  String get identityLoadFailed =>
      'اس آلے کی شناخت لوڈ نہیں ہو سکی۔ دوبارہ کوشش کریں۔';

  @override
  String get chatStorageLoadFailed =>
      'اس ڈیوائس کا محفوظ چیٹ ڈیٹا لوڈ نہیں ہو سکا۔ دوبارہ کوشش کریں۔';

  @override
  String get chatFailedToOpen => 'وہ پیغامات جو کھل نہیں سکے';

  @override
  String get chatProEnvelope => 'مہر بند لفافہ';

  @override
  String chatDeadLetterCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count پیغامات نہیں بھیجے جا سکے',
      one: '1 پیغام نہیں بھیجا جا سکا',
      zero: 'کوئی پیغام نہیں بھیجا جا سکا',
    );
    return '$_temp0';
  }

  @override
  String get chatDeadLetterRetryFailed => 'اب بھی نہیں بھیجا جا سکا';

  @override
  String get chatDeadLetterPermanent =>
      'یہ پیغام اسی حالت میں نہیں بھیجا جا سکتا۔ دوبارہ کوشش سے فائدہ نہیں ہوگا؛ آپ اسے حذف کر سکتے ہیں۔';

  @override
  String get chatDeadLetterAbandon => 'حذف کریں';

  @override
  String get chatDeadLetterAbandonBody =>
      'کیا اس پیغام کو ہمیشہ کے لیے حذف کر دیا جائے؟ یہ نہیں بھیجا جائے گا۔';

  @override
  String get chatDeadLetterAbandonFailed =>
      'حذف نہیں ہو سکا۔ دوبارہ کوشش کریں۔';

  @override
  String get activityTitle => 'سرگرمی';

  @override
  String get activityEmpty => 'یہاں ابھی کوئی سرگرمی نہیں';

  @override
  String activityError(String error) {
    return 'خرابی پیش آئی: $error';
  }

  @override
  String get activityOverviewTitle => 'عمومی جائزہ';

  @override
  String get activityTimelineTitle => 'ٹائم لائن';

  @override
  String get activityMentionsTitle => 'تذکرے';

  @override
  String get activityTasksTitle => 'کام';

  @override
  String get activityApprovalsTitle => 'منظوریاں';

  @override
  String get activityFilesTitle => 'فائلیں';

  @override
  String get activityAgentsTitle => 'ایجنٹس';

  @override
  String get activityRunsTitle => 'رنز';

  @override
  String get activityMessagesTitle => 'پیغامات';

  @override
  String get activityNotificationsTitle => 'اطلاعات';

  @override
  String get activitySearchTitle => 'سرگرمی کی تلاش';

  @override
  String get activitySavedTitle => 'محفوظ شدہ';

  @override
  String get activityHelpTitle => 'مدد';

  @override
  String get activityAccessibilityTitle => 'رسائی';

  @override
  String get activityDiagnosticsTitle => 'تشخیصات';

  @override
  String get activityAuditLogTitle => 'آڈٹ لاگ';

  @override
  String get activityRelayActivityTitle => 'ریلے سرگرمی';

  @override
  String get activityTokenUsageTitle => 'ٹوکن کا استعمال';

  @override
  String get activityMergeQueueTitle => 'ضم کی قطار';

  @override
  String get activityGatesTitle => 'معیار کے دروازے';

  @override
  String get activityExportsTitle => 'برآمدات';

  @override
  String get activityOverviewSubtitle => 'ٹیم کی سرگرمی کا خلاصہ';

  @override
  String get activityTimelineSubtitle => 'تمام واقعات ترتیب سے';

  @override
  String get activityMentionsSubtitle => 'کس نے کب آپ کا ذکر کیا';

  @override
  String get activityTasksSubtitle => 'آپ کے کام اور ان کی حالت';

  @override
  String get activityApprovalsSubtitle =>
      'درخواستیں جنہیں آپ کے فیصلے کی ضرورت ہے';

  @override
  String get activityFilesSubtitle => 'حال ہی میں تبدیل شدہ فائلیں';

  @override
  String get activityAgentsSubtitle => 'ہر ایجنٹ کی حالت';

  @override
  String get activityRunsSubtitle => 'حالیہ رنز اور ان کے نتائج';

  @override
  String get activityMessagesSubtitle => 'ٹیم کے تازہ ترین پیغامات';

  @override
  String get activityNotificationsSubtitle => 'انتباہات جنہیں آپ کی توجہ چاہیے';

  @override
  String get activitySearchSubtitle => 'تمام سرگرمی میں تلاش کریں';

  @override
  String get activitySavedSubtitle => 'واپسی کے لیے محفوظ کردہ اشیاء';

  @override
  String get activityHelpSubtitle => 'ہر اسکرین آسان زبان میں سمجھائی گئی';

  @override
  String get activityAccessibilitySubtitle => 'زوم، تضاد اور اسکرین ریڈر';

  @override
  String get activityDiagnosticsSubtitle => 'نظام کی تفصیلی صحت';

  @override
  String get activityAuditLogSubtitle => 'کس نے کیا اور کب کیا';

  @override
  String get activityRelayActivitySubtitle => 'کنکشن اور ریلے کی حالت';

  @override
  String get activityTokenUsageSubtitle => 'ہر ایجنٹ کا استعمال';

  @override
  String get activityMergeQueueSubtitle => 'ضم کے منتظر حصے';

  @override
  String get activityGatesSubtitle => 'معیار کے گیٹس کے نتائج';

  @override
  String get activityExportsSubtitle => 'سرگرمی اور رپورٹس برآمد کریں';

  @override
  String get activityOverviewHelp =>
      'ٹیم کی سرگرمی کا خلاصہ۔ اسے سرگرمی کے مینو سے کھولیں۔';

  @override
  String get activityTimelineHelp =>
      'تمام واقعات ترتیب سے۔ اسے سرگرمی کے مینو سے کھولیں۔';

  @override
  String get activityMentionsHelp =>
      'کس نے کب آپ کا ذکر کیا۔ اسے سرگرمی کے مینو سے کھولیں۔';

  @override
  String get activityTasksHelp =>
      'آپ کے کام اور ان کی حالت۔ اسے سرگرمی کے مینو سے کھولیں۔';

  @override
  String get activityApprovalsHelp =>
      'درخواستیں جنہیں آپ کے فیصلے کی ضرورت ہے۔ اسے سرگرمی کے مینو سے کھولیں۔';

  @override
  String get activityFilesHelp =>
      'حال ہی میں تبدیل شدہ فائلیں۔ اسے سرگرمی کے مینو سے کھولیں۔';

  @override
  String get activityAgentsHelp =>
      'ہر ایجنٹ کی حالت۔ اسے سرگرمی کے مینو سے کھولیں۔';

  @override
  String get activityRunsHelp =>
      'حالیہ رنز اور ان کے نتائج۔ اسے سرگرمی کے مینو سے کھولیں۔';

  @override
  String get activityMessagesHelp =>
      'ٹیم کے تازہ ترین پیغامات۔ اسے سرگرمی کے مینو سے کھولیں۔';

  @override
  String get activityNotificationsHelp =>
      'انتباہات جنہیں آپ کی توجہ چاہیے۔ اسے سرگرمی کے مینو سے کھولیں۔';

  @override
  String get activitySearchHelp =>
      'تمام سرگرمی میں تلاش کریں۔ اسے سرگرمی کے مینو سے کھولیں۔';

  @override
  String get activitySavedHelp =>
      'واپسی کے لیے محفوظ کردہ اشیاء۔ اسے سرگرمی کے مینو سے کھولیں۔';

  @override
  String get activityHelpHelp =>
      'ہر اسکرین آسان زبان میں سمجھائی گئی۔ اسے سرگرمی کے مینو سے کھولیں۔';

  @override
  String get activityAccessibilityHelp =>
      'زوم، تضاد اور اسکرین ریڈر۔ اسے سرگرمی کے مینو سے کھولیں۔';

  @override
  String get activityDiagnosticsHelp =>
      'نظام کی تفصیلی صحت۔ اسے سرگرمی کے مینو سے کھولیں۔';

  @override
  String get activityAuditLogHelp =>
      'کس نے کیا اور کب کیا۔ اسے سرگرمی کے مینو سے کھولیں۔';

  @override
  String get activityRelayActivityHelp =>
      'کنکشن اور ریلے کی حالت۔ اسے سرگرمی کے مینو سے کھولیں۔';

  @override
  String get activityTokenUsageHelp =>
      'ہر ایجنٹ کا استعمال۔ اسے سرگرمی کے مینو سے کھولیں۔';

  @override
  String get activityMergeQueueHelp =>
      'ضم کے منتظر حصے۔ اسے سرگرمی کے مینو سے کھولیں۔';

  @override
  String get activityGatesHelp =>
      'معیار کے گیٹس کے نتائج۔ اسے سرگرمی کے مینو سے کھولیں۔';

  @override
  String get activityExportsHelp =>
      'سرگرمی اور رپورٹس برآمد کریں۔ اسے سرگرمی کے مینو سے کھولیں۔';

  @override
  String activityScreenPosition(int index, int total) {
    return '$total میں سے اسکرین $index';
  }

  @override
  String get activitySimpleModeSemantics => 'سادہ موڈ';

  @override
  String get activityProModeSemantics => 'پرو موڈ';

  @override
  String get knowledgeTitle => 'علم اور فائلیں';

  @override
  String get knowledgeSearchHint => 'نام، مالک یا کام کے نمبر سے تلاش کریں';

  @override
  String get knowledgeEmpty => 'ابھی کوئی فائل نہیں';

  @override
  String knowledgeNoResults(String query) {
    return '«$query» کے لیے کوئی نتیجہ نہیں';
  }

  @override
  String get knowledgeClearSearch => 'تلاش صاف کریں';

  @override
  String get knowledgeLoading => 'علم لوڈ ہو رہا ہے…';

  @override
  String knowledgeOffline(String time) {
    return 'آف لائن — آخری محفوظ نقل $time سے';
  }

  @override
  String knowledgeUpdated(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'اپ ڈیٹ ہو گیا، $count اشیا',
      one: 'اپ ڈیٹ ہو گیا، 1 شے',
      zero: 'اپ ڈیٹ ہو گیا، 0 اشیا',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeReplaced => 'تبدیل کر دیا گیا';

  @override
  String get knowledgeNew => 'نیا';

  @override
  String knowledgeUploading(int percent) {
    return 'اپ لوڈ ہو رہا ہے $percent%';
  }

  @override
  String get knowledgeUploadFailed => 'اپ لوڈ ناکام';

  @override
  String get knowledgeDownload => 'ڈاؤن لوڈ کریں';

  @override
  String get knowledgeCopyName => 'نام کاپی کریں';

  @override
  String get knowledgeCopyId => 'شناخت کاپی کریں';

  @override
  String get knowledgeCopied => 'کاپی ہو گیا';

  @override
  String get knowledgeNewerVersion => 'یہ فائل نئے ورژن سے تبدیل کر دی گئی ہے';

  @override
  String get knowledgeReload => 'دوبارہ لوڈ کریں';

  @override
  String knowledgeUsage(String used, String total) {
    return '$total میں سے $used';
  }

  @override
  String get knowledgeFilterAll => 'سب';

  @override
  String get knowledgeFilterMine => 'میری فائلیں';

  @override
  String get knowledgeFilterStatus => 'اسٹیٹس فائلیں';

  @override
  String get knowledgeFilterDeliveries => 'ڈیلیوریاں';

  @override
  String get knowledgeFilterImages => 'تصاویر';

  @override
  String get knowledgeFilterLinksNotes => 'لنکس اور نوٹس';

  @override
  String get knowledgeSortNewest => 'حال ہی میں تبدیل شدہ';

  @override
  String get knowledgeSortName => 'نام الف–ی';

  @override
  String get knowledgeSortLargest => 'سب سے بڑی پہلے';

  @override
  String get knowledgeSortOldest => 'سب سے پرانی پہلے';

  @override
  String get knowledgeShowAll => 'سب دکھائیں';

  @override
  String get knowledgeUpdatesAvailable => 'اپ ڈیٹس دستیاب ہیں';

  @override
  String get knowledgeNoPermission => 'اس آئٹم کو کھولنے کی اجازت نہیں';

  @override
  String get knowledgeCancelUpload => 'اپ لوڈ منسوخ کریں';

  @override
  String get knowledgeRemoveLocal => 'مقامی فہرست سے ہٹائیں';

  @override
  String get knowledgeTooLargeToPreview => 'یہاں پیش نظارے کے لیے بہت بڑی';

  @override
  String knowledgeSearchResultsCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count نتائج',
      one: '1 نتیجہ',
      zero: '0 نتائج',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeNoNew => 'کچھ نیا نہیں';

  @override
  String get knowledgeFilterEmpty => 'اس فلٹر میں کوئی آئٹم نہیں';

  @override
  String knowledgeOpenExternal(String host) {
    return 'بیرونی لنک کھولیں: $host';
  }

  @override
  String get knowledgeView => 'دیکھیں';

  @override
  String get knowledgeRefresh => 'تازہ کریں';

  @override
  String knowledgeCachedError(String reason, String time) {
    return 'تازہ نہیں ہو سکا: $reason — $time کی محفوظ نقل دکھائی جا رہی ہے';
  }

  @override
  String get knowledgeJustNow => 'ابھی ابھی';

  @override
  String knowledgeMinutesAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count منٹ پہلے',
      one: '1 منٹ پہلے',
      zero: '0 منٹ پہلے',
    );
    return '$_temp0';
  }

  @override
  String knowledgeHoursAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count گھنٹے پہلے',
      one: '1 گھنٹہ پہلے',
      zero: '0 گھنٹے پہلے',
    );
    return '$_temp0';
  }

  @override
  String knowledgeDaysAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count دن پہلے',
      one: '1 دن پہلے',
      zero: '0 دن پہلے',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeSortBy => 'ترتیب دیں';

  @override
  String get knowledgeFileType => 'فائل کی قسم';

  @override
  String get knowledgeAddedOn => 'شامل کیا گیا';

  @override
  String get knowledgeUnavailableHere => 'یہاں دستیاب نہیں';

  @override
  String get knowledgePreviewUnavailable => 'پیش منظر لوڈ نہیں ہو سکا';

  @override
  String get knowledgeProSection => 'Pro';

  @override
  String get knowledgeIdLabel => 'ID';

  @override
  String get knowledgeHashLabel => 'SHA-256';

  @override
  String get knowledgeDetailNotFound => 'یہ آئٹم اب موجود نہیں';

  @override
  String get knowledgeLoadMore => 'مزید لوڈ کریں';

  @override
  String knowledgeShowingCount(int visible, int total) {
    return '$total میں سے $visible دکھائے جا رہے ہیں';
  }

  @override
  String knowledgeStaleCache(String time) {
    return '$time کی محفوظ نقل پرانی ہو سکتی ہے';
  }

  @override
  String get homeTitle => 'Majlis — آپ کی ٹیم';

  @override
  String get homeLeader => 'لیڈر';

  @override
  String get homeLeaderRole => 'ٹیم کی قیادت اور جائزہ لیتا ہے';

  @override
  String get homeWorkingNow => 'ابھی کام کر رہا ہے';

  @override
  String get homeLeaderTask =>
      'ہر انداز اور وسیلہ ہمارے کام پر لاگو کر رہا ہے اور ذخیرے کو Majlis میں حقیقی قدر میں بدل رہا ہے۔';

  @override
  String get homeProgressLabel => 'نفاذ کے کام کی پیش رفت';

  @override
  String homeProgressGates(int percent, int passed, int total) {
    return '$percent% — جانچیں $passed/$total';
  }

  @override
  String get homeTeamMembers => 'ٹیم کے ارکان';

  @override
  String homeTeamSummary(int count) {
    return '$count ایجنٹس — سب کے نمبر شدہ کام ہیں';
  }

  @override
  String get homeNewTask => 'نیا کام';

  @override
  String get homeNavTeam => 'ٹیم';

  @override
  String get routerProMode => 'پرو موڈ';

  @override
  String get routerProModeOnSubtitle => 'گہری اسکرینیں کھلی ہیں';

  @override
  String get routerProModeOffSubtitle =>
      'صرف سادہ سطح — گہری اسکرینوں کے لیے اسے آن کریں';

  @override
  String get routerProTools => 'پرو اوزار';

  @override
  String get routerProToolsBody =>
      'گہرائی کی اسکرینیں اپنے حصوں کے ساتھ آئیں گی';

  @override
  String get routerNotFound => 'یہ صفحہ موجود نہیں ہے';

  @override
  String get routerBackToTeam => 'ٹیم کی طرف واپس';

  @override
  String get homeLeaderInitial => 'ل';

  @override
  String get homeStateWorking => 'عمل جاری';

  @override
  String get homeStateThinking => 'سوچ میں';

  @override
  String get homeStateWaiting => 'منتظر';

  @override
  String get activityStubTitle => 'نمونہ ڈیٹا';

  @override
  String get activityStubDetail => 'آزمائشی ڈیٹا — اصل سرگرمی نہیں۔';

  @override
  String get homeMemberTaskReview => 'ضم سے پہلے مجلس کے حصوں کا جائزہ';

  @override
  String get homeMemberTaskGuide => 'ایپ گائیڈ اور ٹیسٹ تیار کر رہا ہے';

  @override
  String get homeMemberTaskAwaitingReview => 'غیر عامل کے جائزے کا منتظر';

  @override
  String knowledgeSizeBytes(String value) {
    return '$value بائٹ';
  }

  @override
  String knowledgeSizeKilobytes(String value) {
    return '$value کلو بائٹ';
  }

  @override
  String knowledgeSizeMegabytes(String value) {
    return '$value میگا بائٹ';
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
  String get decisionInboxTitle => 'فیصلے';

  @override
  String get decisionInboxEmptyTitle => 'سب مکمل';

  @override
  String get decisionInboxEmptyDetail => 'کچھ بھی آپ کے جواب کا منتظر نہیں۔';

  @override
  String get decisionInboxApprove => 'منظور کریں';

  @override
  String get decisionInboxReject => 'مسترد کریں';

  @override
  String get decisionInboxUrgencyLow => 'کم';

  @override
  String get decisionInboxUrgencyNormal => 'معمول';

  @override
  String get decisionInboxUrgencyHigh => 'زیادہ';

  @override
  String decisionInboxPendingCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count فیصلے کے منتظر',
      one: '1 فیصلے کا منتظر',
      zero: '0 فیصلے کے منتظر',
    );
    return '$_temp0';
  }

  @override
  String get relayConfigTitle => 'ریلے ترتیبات';

  @override
  String get relayEndpoint => 'ریلے اینڈ پوائنٹ (https)';

  @override
  String get relayEnqueueToken => 'بھیجنے کا ٹوکن';

  @override
  String get relayPollToken => 'وصولی کا ٹوکن';

  @override
  String get relayAckToken => 'تصدیق کا ٹوکن';

  @override
  String get relaySave => 'ریلے محفوظ کریں';

  @override
  String get relayClear => 'ریلے صاف کریں';

  @override
  String get relayClearConfirmBody =>
      'اس ڈیوائس سے محفوظ ریلے اینڈ پوائنٹ اور ٹوکن ہٹا دیں؟ ریلے استعمال کرنے کے لیے آپ کو وہ دوبارہ درج کرنا ہوں گے۔';

  @override
  String get relaySaved =>
      'ریلے محفوظ ہو گیا۔ ایپ دوبارہ شروع ہونے پر استعمال ہوگا۔';

  @override
  String get relayCleared =>
      'ریلے صاف ہو گیا۔ ایپ دوبارہ شروع ہونے پر مقامی لوپ بیک استعمال ہوگا۔';

  @override
  String get relayInvalid =>
      'اینڈ پوائنٹ اور ٹوکن جانچیں: https اینڈ پوائنٹ اور تینوں ٹوکن ضروری ہیں۔';

  @override
  String get relayLoadFailed =>
      'اس آلے پر ریلے ترتیبات پڑھی یا محفوظ نہیں ہو سکیں۔';

  @override
  String get relayRestartNote =>
      'صرف اس آلے کے محفوظ اسٹور میں رکھا جاتا ہے۔ تبدیلیاں ایپ دوبارہ شروع ہونے پر لاگو ہوتی ہیں۔';

  @override
  String get chatRelayNotice =>
      'آپ کی ریلے چیٹ: پیغامات اس آلے پر مہر بند ہو کر آپ کے ترتیب دیے ریلے سے بھیجے جاتے ہیں';

  @override
  String get peerPairingTitle => 'ساتھی جوڑنا';

  @override
  String get peerYourCode => 'آپ کا جوڑنے کا کوڈ (بانٹنا محفوظ ہے)';

  @override
  String get peerYourFingerprint => 'آپ کا فنگر پرنٹ';

  @override
  String get peerCodeLabel => 'ساتھی کا جوڑنے کا کوڈ';

  @override
  String get peerSave => 'ساتھی جوڑیں';

  @override
  String get peerClear => 'جوڑ ختم کریں';

  @override
  String get peerClearConfirmBody =>
      'اس ڈیوائس سے محفوظ جوڑی ہٹا دیں؟ جوڑی بنانے کے لیے آپ کو دوسرے ڈیوائس کا جوڑی کوڈ دوبارہ درکار ہوگا۔';

  @override
  String get peerSaved =>
      'ساتھی جڑ گیا۔ ایپ دوبارہ شروع ہونے پر، اگر آپ کا ریلے ترتیب شدہ ہے تو ساتھی چیٹ استعمال ہوگی۔';

  @override
  String get peerCleared =>
      'جوڑ ختم ہو گیا۔ ایپ دوبارہ شروع ہونے پر خود سے چیٹ استعمال ہوگی۔';

  @override
  String get peerInvalid =>
      'جوڑنے کا کوڈ جانچیں: یہ ساتھی کے آلے کا مکمل کوڈ ہونا چاہیے، آپ کا نہیں۔';

  @override
  String get peerLoadFailed => 'اس آلے پر جوڑ پڑھا یا محفوظ نہیں ہو سکا۔';

  @override
  String get peerRestartNote =>
      'صرف اس آلے کے محفوظ ذخیرے میں رکھا جاتا ہے۔ تبدیلیاں ایپ دوبارہ شروع ہونے پر لاگو ہوتی ہیں، اور ساتھی چیٹ کو آپ کے ترتیب شدہ ریلے کی بھی ضرورت ہے۔ قابلِ اعتماد ذریعے سے ساتھی کے ساتھ فنگر پرنٹ ملائیں۔ دونوں آلے ایک ہی ریلے استعمال کریں۔';

  @override
  String get peerPairedFingerprint => 'جڑے ہوئے ساتھی کا فنگر پرنٹ';

  @override
  String get chatPeerNotice =>
      'ساتھی چیٹ: پیغامات اس آلے پر آپ کے جڑے ہوئے ساتھی کے لیے سیل ہو کر آپ کے ترتیب شدہ ریلے سے بھیجے جاتے ہیں';
}
