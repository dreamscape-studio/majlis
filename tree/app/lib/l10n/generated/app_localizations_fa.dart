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
  String get home => 'خانه';

  @override
  String get agents => 'عامل‌ها';

  @override
  String get tasks => 'وظایف';

  @override
  String get knowledge => 'دانش';

  @override
  String get settings => 'تنظیمات';

  @override
  String get ambassador => 'سفیر';

  @override
  String get addAgent => 'افزودن عامل';

  @override
  String get search => 'جستجو';

  @override
  String get save => 'ذخیره';

  @override
  String get cancel => 'لغو';

  @override
  String get delete => 'حذف';

  @override
  String get edit => 'ویرایش';

  @override
  String get done => 'انجام شد';

  @override
  String get back => 'بازگشت';

  @override
  String get next => 'بعدی';

  @override
  String get loading => 'در حال بارگذاری…';

  @override
  String get errorGeneric => 'مشکلی پیش آمد';

  @override
  String get emptyState => 'هنوز چیزی اینجا نیست';

  @override
  String get retry => 'تلاش دوباره';

  @override
  String get signIn => 'ورود';

  @override
  String get signOut => 'خروج';

  @override
  String get profile => 'نمایه';

  @override
  String get notifications => 'اعلان‌ها';

  @override
  String get language => 'زبان';

  @override
  String get theme => 'پوسته';

  @override
  String get simpleMode => 'ساده';

  @override
  String get proMode => 'حرفه‌ای';

  @override
  String get statusOnline => 'آنلاین';

  @override
  String get statusOffline => 'آفلاین';

  @override
  String get statusBusy => 'مشغول';

  @override
  String get waiting => 'در انتظار';

  @override
  String get connected => 'متصل';

  @override
  String get disconnected => 'قطع شده';

  @override
  String get confirm => 'تأیید';

  @override
  String get close => 'بستن';

  @override
  String get help => 'راهنما';

  @override
  String get about => 'درباره';

  @override
  String version(String version) {
    return 'نسخه $version';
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
      other: '$count وظیفه',
      one: '1 وظیفه',
      zero: 'وظیفه‌ای نیست',
    );
    return '$_temp0';
  }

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
  String get chatSendFailed => 'ارسال نشد';

  @override
  String get chatFailedToOpen => 'پیام‌هایی که باز نشدند';

  @override
  String get chatProEnvelope => 'پاکت مهرشده';

  @override
  String get activityTitle => 'فعالیت';

  @override
  String get activityEmpty => 'هنوز فعالیتی اینجا نیست';

  @override
  String activityError(String error) {
    return 'خطایی رخ داد: $error';
  }
}
