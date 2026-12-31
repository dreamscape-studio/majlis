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
  String get home => 'ہوم';

  @override
  String get agents => 'ایجنٹس';

  @override
  String get tasks => 'کام';

  @override
  String get knowledge => 'علم';

  @override
  String get settings => 'ترتیبات';

  @override
  String get ambassador => 'سفیر';

  @override
  String get addAgent => 'ایجنٹ شامل کریں';

  @override
  String get search => 'تلاش';

  @override
  String get save => 'محفوظ کریں';

  @override
  String get cancel => 'منسوخ کریں';

  @override
  String get delete => 'حذف کریں';

  @override
  String get edit => 'ترمیم کریں';

  @override
  String get done => 'ہو گیا';

  @override
  String get back => 'واپس';

  @override
  String get next => 'آگے';

  @override
  String get loading => 'لوڈ ہو رہا ہے…';

  @override
  String get errorGeneric => 'کچھ غلط ہو گیا';

  @override
  String get emptyState => 'ابھی یہاں کچھ نہیں';

  @override
  String get retry => 'دوبارہ کوشش کریں';

  @override
  String get signIn => 'سائن ان کریں';

  @override
  String get signOut => 'سائن آؤٹ کریں';

  @override
  String get profile => 'پروفائل';

  @override
  String get notifications => 'اطلاعات';

  @override
  String get language => 'زبان';

  @override
  String get theme => 'تھیم';

  @override
  String get simpleMode => 'سادہ';

  @override
  String get proMode => 'پرو';

  @override
  String get statusOnline => 'آن لائن';

  @override
  String get statusOffline => 'آف لائن';

  @override
  String get statusBusy => 'مصروف';

  @override
  String get waiting => 'انتظار';

  @override
  String get connected => 'منسلک';

  @override
  String get disconnected => 'منقطع';

  @override
  String get confirm => 'تصدیق کریں';

  @override
  String get close => 'بند کریں';

  @override
  String get help => 'مدد';

  @override
  String get about => 'بارے میں';

  @override
  String version(String version) {
    return 'ورژن $version';
  }

  @override
  String welcomeUser(String name) {
    return 'خوش آمدید، $name';
  }

  @override
  String taskCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count کام',
      one: '1 کام',
      zero: 'کوئی کام نہیں',
    );
    return '$_temp0';
  }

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
  String get chatSendFailed => 'بھیجا نہیں جا سکا';

  @override
  String get chatFailedToOpen => 'وہ پیغامات جو کھل نہیں سکے';

  @override
  String get chatProEnvelope => 'مہر بند لفافہ';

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
}
