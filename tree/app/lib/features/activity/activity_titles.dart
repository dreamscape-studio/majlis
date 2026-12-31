import '../../l10n/generated/app_localizations.dart';
import 'activity_catalog.dart';

/// Localized Activity catalog titles (Q08), subtitles and help
/// bodies: one ARB key per catalog screen id
/// (`activity<Screen>Title` / `activity<Screen>Subtitle` /
/// `activity<Screen>Help`), present in all 14 catalogs — no locale
/// falls back for titles, subtitles or help. Unknown ids throw.
extension ActivityScreenLocalization on ActivityScreenSpec {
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

  String localizedSubtitle(AppLocalizations l10n) => switch (id) {
    'overview' => l10n.activityOverviewSubtitle,
    'timeline' => l10n.activityTimelineSubtitle,
    'mentions' => l10n.activityMentionsSubtitle,
    'tasks' => l10n.activityTasksSubtitle,
    'approvals' => l10n.activityApprovalsSubtitle,
    'files' => l10n.activityFilesSubtitle,
    'agents' => l10n.activityAgentsSubtitle,
    'runs' => l10n.activityRunsSubtitle,
    'messages' => l10n.activityMessagesSubtitle,
    'notifications' => l10n.activityNotificationsSubtitle,
    'search' => l10n.activitySearchSubtitle,
    'saved' => l10n.activitySavedSubtitle,
    'help' => l10n.activityHelpSubtitle,
    'accessibility' => l10n.activityAccessibilitySubtitle,
    'diagnostics' => l10n.activityDiagnosticsSubtitle,
    'audit_log' => l10n.activityAuditLogSubtitle,
    'relay_activity' => l10n.activityRelayActivitySubtitle,
    'token_usage' => l10n.activityTokenUsageSubtitle,
    'merge_queue' => l10n.activityMergeQueueSubtitle,
    'gates' => l10n.activityGatesSubtitle,
    'exports' => l10n.activityExportsSubtitle,
    _ => throw StateError('No localized subtitle for activity screen "$id"'),
  };

  String localizedHelp(AppLocalizations l10n) => switch (id) {
    'overview' => l10n.activityOverviewHelp,
    'timeline' => l10n.activityTimelineHelp,
    'mentions' => l10n.activityMentionsHelp,
    'tasks' => l10n.activityTasksHelp,
    'approvals' => l10n.activityApprovalsHelp,
    'files' => l10n.activityFilesHelp,
    'agents' => l10n.activityAgentsHelp,
    'runs' => l10n.activityRunsHelp,
    'messages' => l10n.activityMessagesHelp,
    'notifications' => l10n.activityNotificationsHelp,
    'search' => l10n.activitySearchHelp,
    'saved' => l10n.activitySavedHelp,
    'help' => l10n.activityHelpHelp,
    'accessibility' => l10n.activityAccessibilityHelp,
    'diagnostics' => l10n.activityDiagnosticsHelp,
    'audit_log' => l10n.activityAuditLogHelp,
    'relay_activity' => l10n.activityRelayActivityHelp,
    'token_usage' => l10n.activityTokenUsageHelp,
    'merge_queue' => l10n.activityMergeQueueHelp,
    'gates' => l10n.activityGatesHelp,
    'exports' => l10n.activityExportsHelp,
    _ => throw StateError('No localized help for activity screen "$id"'),
  };
}
