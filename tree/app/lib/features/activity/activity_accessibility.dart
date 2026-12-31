import 'package:flutter/material.dart';

import '../../l10n/generated/app_localizations.dart';
import 'activity_catalog.dart';
import 'activity_titles.dart';

/// FD3 CA2DX4 layer: catalog-driven accessibility semantics.
/// Every Activity screen announces its localized title (Q08) +
/// localized subtitle + tier + position; tier/position fragments
/// are still Arabic pending their slice. HELP and ACCESSIBILITY stay ungated and
/// reachable with large text and screen readers in Simple mode.
class ActivitySemantics extends StatelessWidget {
  const ActivitySemantics({
    super.key,
    required this.spec,
    required this.child,
  });

  final ActivityScreenSpec spec;
  final Widget child;

  String label(AppLocalizations l10n) {
    final index = ActivityCatalog.screens.indexOf(spec) + 1;
    final tier = spec.isPro ? 'محترفين' : 'بسيط';
    return '${spec.localizedTitle(l10n)}. ${spec.localizedSubtitle(l10n)}. '
        'شاشة $index من 21. وضع $tier.';
  }

  @override
  Widget build(BuildContext context) {
    return Semantics(
      container: true,
      label: label(AppLocalizations.of(context)),
      child: ExcludeSemantics(child: child),
    );
  }
}

/// Help content keyed by catalog id — one entry per screen, checked
/// complete by test, so a new screen cannot ship without help.
abstract final class ActivityHelp {
  static const Map<String, String> bodyById = {
    'overview': 'ملخص نشاط الفريق. افتحها من قائمة النشاط.',
    'timeline': 'كل الأحداث بالترتيب. افتحها من قائمة النشاط.',
    'mentions': 'من ذكرك ومتى. افتحها من قائمة النشاط.',
    'tasks': 'مهامك وحالتها. افتحها من قائمة النشاط.',
    'approvals': 'طلبات تحتاج قرارك. افتحها من قائمة النشاط.',
    'files': 'ملفات تغيرت مؤخرًا. افتحها من قائمة النشاط.',
    'agents': 'حالة كل وكيل. افتحها من قائمة النشاط.',
    'runs': 'تشغيلات حديثة ونتائجها. افتحها من قائمة النشاط.',
    'messages': 'رسائل الفريق الأخيرة. افتحها من قائمة النشاط.',
    'notifications': 'تنبيهات تحتاج انتباهك. افتحها من قائمة النشاط.',
    'search': 'ابحث في كل النشاط. افتحها من قائمة النشاط.',
    'saved': 'عناصر حفظتها للرجوع. افتحها من قائمة النشاط.',
    'help': 'شرح كل شاشة بلغة بسيطة. افتحها من قائمة النشاط.',
    'accessibility': 'تكبير وتباين وقارئ شاشة. افتحها من قائمة النشاط.',
    'diagnostics': 'صحة النظام بالتفصيل. افتحها من قائمة النشاط.',
    'audit_log': 'من فعل ماذا ومتى. افتحها من قائمة النشاط.',
    'relay_activity': 'حالة الاتصال والترحيل. افتحها من قائمة النشاط.',
    'token_usage': 'استهلاك كل وكيل. افتحها من قائمة النشاط.',
    'merge_queue': 'شرائح تنتظر الدمج. افتحها من قائمة النشاط.',
    'gates': 'نتائج بوابات الجودة. افتحها من قائمة النشاط.',
    'exports': 'تصدير النشاط والتقارير. افتحها من قائمة النشاط.',
  };

  static String? bodyFor(String id) => bodyById[id];
}
