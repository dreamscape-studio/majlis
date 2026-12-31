// Activity catalog: the single source of truth for all 21 Activity
// screens. Routes, navigation, guards and tests read this list only;
// no route or tier is duplicated anywhere else (FD2 dedupe). Screen
// titles and subtitles live in the ARB catalogs keyed by id
// (activity_titles.dart, Q08 + subtitles slice).
// HELP and ACCESSIBILITY are Simple-tier and ungated:
// reachable in every mode, never behind the Pro guard.
import 'package:flutter/material.dart';

enum ActivityTier { simple, pro }

class ActivityScreenSpec {
  const ActivityScreenSpec({
    required this.id,
    required this.tier,
    required this.icon,
    this.ungated = false,
  });

  final String id;
  final ActivityTier tier;
  final IconData icon;

  /// True only for HELP and ACCESSIBILITY: the router guard must
  /// never redirect these, in any mode, ever.
  final bool ungated;

  String get route => '/activity/$id';
  bool get isPro => tier == ActivityTier.pro;
}

abstract final class ActivityCatalog {
  static const List<ActivityScreenSpec> screens = [
    ActivityScreenSpec(id: 'overview', tier: ActivityTier.simple, icon: Icons.dashboard),
    ActivityScreenSpec(id: 'timeline', tier: ActivityTier.simple, icon: Icons.timeline),
    ActivityScreenSpec(id: 'mentions', tier: ActivityTier.simple, icon: Icons.alternate_email),
    ActivityScreenSpec(id: 'tasks', tier: ActivityTier.simple, icon: Icons.task_alt),
    ActivityScreenSpec(id: 'approvals', tier: ActivityTier.simple, icon: Icons.approval),
    ActivityScreenSpec(id: 'files', tier: ActivityTier.simple, icon: Icons.folder_open),
    ActivityScreenSpec(id: 'agents', tier: ActivityTier.simple, icon: Icons.smart_toy),
    ActivityScreenSpec(id: 'runs', tier: ActivityTier.simple, icon: Icons.play_circle_outline),
    ActivityScreenSpec(id: 'messages', tier: ActivityTier.simple, icon: Icons.forum),
    ActivityScreenSpec(id: 'notifications', tier: ActivityTier.simple, icon: Icons.notifications),
    ActivityScreenSpec(id: 'search', tier: ActivityTier.simple, icon: Icons.search),
    ActivityScreenSpec(id: 'saved', tier: ActivityTier.simple, icon: Icons.bookmark_border),
    ActivityScreenSpec(id: 'help', tier: ActivityTier.simple, icon: Icons.help_outline, ungated: true),
    ActivityScreenSpec(id: 'accessibility', tier: ActivityTier.simple, icon: Icons.accessibility_new, ungated: true),
    ActivityScreenSpec(id: 'diagnostics', tier: ActivityTier.pro, icon: Icons.monitor_heart),
    ActivityScreenSpec(id: 'audit_log', tier: ActivityTier.pro, icon: Icons.receipt_long),
    ActivityScreenSpec(id: 'relay_activity', tier: ActivityTier.pro, icon: Icons.hub),
    ActivityScreenSpec(id: 'token_usage', tier: ActivityTier.pro, icon: Icons.token),
    ActivityScreenSpec(id: 'merge_queue', tier: ActivityTier.pro, icon: Icons.merge),
    ActivityScreenSpec(id: 'gates', tier: ActivityTier.pro, icon: Icons.verified_user),
    ActivityScreenSpec(id: 'exports', tier: ActivityTier.pro, icon: Icons.ios_share),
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
