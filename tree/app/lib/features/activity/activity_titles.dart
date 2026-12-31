import '../../l10n/generated/app_localizations.dart';
import 'activity_catalog.dart';

/// Localized Activity catalog titles (Q08): one ARB key per catalog
/// screen id (`activity<Screen>Title`), present in all 14 catalogs —
/// no locale falls back for titles. Subtitles/help/semantics
/// fragments are still Arabic in the catalog/accessibility files
/// (next slice, not silently half-claimed here).
extension ActivityScreenTitle on ActivityScreenSpec {
  String localizedTitle(AppLocalizations l10n) => switch (id) {
    'overview' => l10n.activityOverviewTitle,
    'timeline' => l10n.activityTimelineTitle,
    'mentions' => l10n.activityMentionsTitle,
    'tasks' => l10n.activityTasksTitle,
    'approvals' => l10n.activityApprovalsTitle,
    'files' => l10n.activityFilesTitle,
    'agents' => l10n.activityAgentsTitle,
    'runs' => l10n.activityRunsTitle,
    'messages' => l10n.activityMessagesTitle,
    'notifications' => l10n.activityNotificationsTitle,
    'search' => l10n.activitySearchTitle,
    'saved' => l10n.activitySavedTitle,
    'help' => l10n.activityHelpTitle,
    'accessibility' => l10n.activityAccessibilityTitle,
    'diagnostics' => l10n.activityDiagnosticsTitle,
    'audit_log' => l10n.activityAuditLogTitle,
    'relay_activity' => l10n.activityRelayActivityTitle,
    'token_usage' => l10n.activityTokenUsageTitle,
    'merge_queue' => l10n.activityMergeQueueTitle,
    'gates' => l10n.activityGatesTitle,
    'exports' => l10n.activityExportsTitle,
    _ => throw StateError('No localized title for activity screen "$id"'),
  };
}
