// Activity catalog: the single source of truth for all 21 Activity
// screens. Routes, navigation, guards and tests read this list only;
// no screen title, route or tier is duplicated anywhere else
// (FD2 dedupe). HELP and ACCESSIBILITY are Simple-tier and ungated:
// reachable in every mode, never behind the Pro guard.
import 'package:flutter/material.dart';

enum ActivityTier { simple, pro }

class ActivityScreenSpec {
  const ActivityScreenSpec({
    required this.id,
    required this.tier,
    required this.icon,
    required this.title,
    required this.subtitle,
    this.ungated = false,
  });

  final String id;
  final ActivityTier tier;
  final IconData icon;
  final String title;
  final String subtitle;

  /// True only for HELP and ACCESSIBILITY: the router guard must
  /// never redirect these, in any mode, ever.
  final bool ungated;

  String get route => '/activity/$id';
  bool get isPro => tier == ActivityTier.pro;
}

abstract final class ActivityCatalog {
  static const List<ActivityScreenSpec> screens = [
    ActivityScreenSpec(id: 'overview', tier: ActivityTier.simple, icon: Icons.dashboard, title: 'نظرة عامة', subtitle: 'ملخص نشاط الفريق'),
    ActivityScreenSpec(id: 'timeline', tier: ActivityTier.simple, icon: Icons.timeline, title: 'الخط الزمني', subtitle: 'كل الأحداث بالترتيب'),
    ActivityScreenSpec(id: 'mentions', tier: ActivityTier.simple, icon: Icons.alternate_email, title: 'الإشارات', subtitle: 'من ذكرك ومتى'),
    ActivityScreenSpec(id: 'tasks', tier: ActivityTier.simple, icon: Icons.task_alt, title: 'المهام', subtitle: 'مهامك وحالتها'),
    ActivityScreenSpec(id: 'approvals', tier: ActivityTier.simple, icon: Icons.approval, title: 'الموافقات', subtitle: 'طلبات تحتاج قرارك'),
    ActivityScreenSpec(id: 'files', tier: ActivityTier.simple, icon: Icons.folder_open, title: 'الملفات', subtitle: 'ملفات تغيرت مؤخرًا'),
    ActivityScreenSpec(id: 'agents', tier: ActivityTier.simple, icon: Icons.smart_toy, title: 'الوكلاء', subtitle: 'حالة كل وكيل'),
    ActivityScreenSpec(id: 'runs', tier: ActivityTier.simple, icon: Icons.play_circle_outline, title: 'التشغيلات', subtitle: 'تشغيلات حديثة ونتائجها'),
    ActivityScreenSpec(id: 'messages', tier: ActivityTier.simple, icon: Icons.forum, title: 'الرسائل', subtitle: 'رسائل الفريق الأخيرة'),
    ActivityScreenSpec(id: 'notifications', tier: ActivityTier.simple, icon: Icons.notifications, title: 'الإشعارات', subtitle: 'تنبيهات تحتاج انتباهك'),
    ActivityScreenSpec(id: 'search', tier: ActivityTier.simple, icon: Icons.search, title: 'بحث النشاط', subtitle: 'ابحث في كل النشاط'),
    ActivityScreenSpec(id: 'saved', tier: ActivityTier.simple, icon: Icons.bookmark_border, title: 'المحفوظات', subtitle: 'عناصر حفظتها للرجوع'),
    ActivityScreenSpec(id: 'help', tier: ActivityTier.simple, icon: Icons.help_outline, title: 'المساعدة', subtitle: 'شرح كل شاشة بلغة بسيطة', ungated: true),
    ActivityScreenSpec(id: 'accessibility', tier: ActivityTier.simple, icon: Icons.accessibility_new, title: 'إمكانية الوصول', subtitle: 'تكبير وتباين وقارئ شاشة', ungated: true),
    ActivityScreenSpec(id: 'diagnostics', tier: ActivityTier.pro, icon: Icons.monitor_heart, title: 'التشخيصات', subtitle: 'صحة النظام بالتفصيل'),
    ActivityScreenSpec(id: 'audit_log', tier: ActivityTier.pro, icon: Icons.receipt_long, title: 'سجل التدقيق', subtitle: 'من فعل ماذا ومتى'),
    ActivityScreenSpec(id: 'relay_activity', tier: ActivityTier.pro, icon: Icons.hub, title: 'نشاط المرحل', subtitle: 'حالة الاتصال والترحيل'),
    ActivityScreenSpec(id: 'token_usage', tier: ActivityTier.pro, icon: Icons.token, title: 'استهلاك الرموز', subtitle: 'استهلاك كل وكيل'),
    ActivityScreenSpec(id: 'merge_queue', tier: ActivityTier.pro, icon: Icons.merge, title: 'قائمة الدمج', subtitle: 'شرائح تنتظر الدمج'),
    ActivityScreenSpec(id: 'gates', tier: ActivityTier.pro, icon: Icons.verified_user, title: 'البوابات', subtitle: 'نتائج بوابات الجودة'),
    ActivityScreenSpec(id: 'exports', tier: ActivityTier.pro, icon: Icons.ios_share, title: 'التصدير', subtitle: 'تصدير النشاط والتقارير'),
  ];

  static List<ActivityScreenSpec> get simple =>
      screens.where((s) => s.tier == ActivityTier.simple).toList();

  static List<ActivityScreenSpec> get pro =>
      screens.where((s) => s.tier == ActivityTier.pro).toList();

  static List<ActivityScreenSpec> visibleIn({required bool proMode}) =>
      proMode ? screens : simple;

  static ActivityScreenSpec? byId(String id) {
    for (final s in screens) {
      if (s.id == id) return s;
    }
    return null;
  }

  static ActivityScreenSpec? byRoute(String route) {
    for (final s in screens) {
      if (s.route == route) return s;
    }
    return null;
  }

  /// Guard rule, one place: Pro screens redirect in Simple mode;
  /// ungated screens (HELP, ACCESSIBILITY) never redirect.
  static bool needsRedirect(String route, {required bool proMode}) {
    final spec = byRoute(route);
    if (spec == null || spec.ungated) return false;
    return spec.isPro && !proMode;
  }
}
