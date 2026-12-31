// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for English (`en`).
class AppLocalizationsEn extends AppLocalizations {
  AppLocalizationsEn([String locale = 'en']) : super(locale);

  @override
  String get appName => 'Majlis';

  @override
  String get home => 'Home';

  @override
  String get agents => 'Agents';

  @override
  String get tasks => 'Tasks';

  @override
  String get knowledge => 'Knowledge';

  @override
  String get settings => 'Settings';

  @override
  String get ambassador => 'Ambassador';

  @override
  String get addAgent => 'Add agent';

  @override
  String get search => 'Search';

  @override
  String get save => 'Save';

  @override
  String get cancel => 'Cancel';

  @override
  String get delete => 'Delete';

  @override
  String get edit => 'Edit';

  @override
  String get done => 'Done';

  @override
  String get back => 'Back';

  @override
  String get next => 'Next';

  @override
  String get loading => 'Loading…';

  @override
  String get errorGeneric => 'Something went wrong';

  @override
  String get emptyState => 'Nothing here yet';

  @override
  String get retry => 'Retry';

  @override
  String get signIn => 'Sign in';

  @override
  String get signOut => 'Sign out';

  @override
  String get profile => 'Profile';

  @override
  String get notifications => 'Notifications';

  @override
  String get language => 'Language';

  @override
  String get theme => 'Theme';

  @override
  String get simpleMode => 'Simple';

  @override
  String get proMode => 'Pro';

  @override
  String get statusOnline => 'Online';

  @override
  String get statusOffline => 'Offline';

  @override
  String get statusBusy => 'Busy';

  @override
  String get waiting => 'Waiting';

  @override
  String get connected => 'Connected';

  @override
  String get disconnected => 'Disconnected';

  @override
  String get confirm => 'Confirm';

  @override
  String get close => 'Close';

  @override
  String get help => 'Help';

  @override
  String get about => 'About';

  @override
  String version(String version) {
    return 'Version $version';
  }

  @override
  String welcomeUser(String name) {
    return 'Welcome, $name';
  }

  @override
  String taskCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count tasks',
      one: '1 task',
      zero: 'No tasks',
    );
    return '$_temp0';
  }

  @override
  String get chatTitle => 'Chat';

  @override
  String get chatMessages => 'Messages';

  @override
  String get chatLoopbackNotice =>
      'Local loopback chat: messages are sealed and opened on this device via the local relay';

  @override
  String get chatEmpty => 'No messages yet — write the first one';

  @override
  String get chatComposeHint => 'Write a message…';

  @override
  String get chatSend => 'Send';

  @override
  String get chatRefresh => 'Refresh';

  @override
  String get chatSendFailed => 'Could not send';

  @override
  String get chatFailedToOpen => 'Messages that could not be opened';

  @override
  String get chatProEnvelope => 'Sealed envelope';

  @override
  String get activityTitle => 'Activity';

  @override
  String get activityEmpty => 'No activity here yet';

  @override
  String activityError(String error) {
    return 'An error occurred: $error';
  }

  @override
  String get activityOverviewTitle => 'Overview';

  @override
  String get activityTimelineTitle => 'Timeline';

  @override
  String get activityMentionsTitle => 'Mentions';

  @override
  String get activityTasksTitle => 'Tasks';

  @override
  String get activityApprovalsTitle => 'Approvals';

  @override
  String get activityFilesTitle => 'Files';

  @override
  String get activityAgentsTitle => 'Agents';

  @override
  String get activityRunsTitle => 'Runs';

  @override
  String get activityMessagesTitle => 'Messages';

  @override
  String get activityNotificationsTitle => 'Notifications';

  @override
  String get activitySearchTitle => 'Search activity';

  @override
  String get activitySavedTitle => 'Saved';

  @override
  String get activityHelpTitle => 'Help';

  @override
  String get activityAccessibilityTitle => 'Accessibility';

  @override
  String get activityDiagnosticsTitle => 'Diagnostics';

  @override
  String get activityAuditLogTitle => 'Audit log';

  @override
  String get activityRelayActivityTitle => 'Relay activity';

  @override
  String get activityTokenUsageTitle => 'Token usage';

  @override
  String get activityMergeQueueTitle => 'Merge queue';

  @override
  String get activityGatesTitle => 'Gates';

  @override
  String get activityExportsTitle => 'Exports';

  @override
  String get activityOverviewSubtitle => 'Summary of team activity';

  @override
  String get activityTimelineSubtitle => 'All events in order';

  @override
  String get activityMentionsSubtitle => 'Who mentioned you and when';

  @override
  String get activityTasksSubtitle => 'Your tasks and their status';

  @override
  String get activityApprovalsSubtitle => 'Requests needing your decision';

  @override
  String get activityFilesSubtitle => 'Recently changed files';

  @override
  String get activityAgentsSubtitle => 'Status of each agent';

  @override
  String get activityRunsSubtitle => 'Recent runs and their results';

  @override
  String get activityMessagesSubtitle => 'Latest team messages';

  @override
  String get activityNotificationsSubtitle => 'Alerts needing your attention';

  @override
  String get activitySearchSubtitle => 'Search all activity';

  @override
  String get activitySavedSubtitle => 'Items you saved to revisit';

  @override
  String get activityHelpSubtitle => 'Every screen explained in plain language';

  @override
  String get activityAccessibilitySubtitle => 'Zoom, contrast and screen reader';

  @override
  String get activityDiagnosticsSubtitle => 'Detailed system health';

  @override
  String get activityAuditLogSubtitle => 'Who did what and when';

  @override
  String get activityRelayActivitySubtitle => 'Connection and relay status';

  @override
  String get activityTokenUsageSubtitle => 'Usage by each agent';

  @override
  String get activityMergeQueueSubtitle => 'Slices waiting to merge';

  @override
  String get activityGatesSubtitle => 'Quality gate results';

  @override
  String get activityExportsSubtitle => 'Export activity and reports';

  @override
  String get activityOverviewHelp => 'Summary of team activity. Open it from the Activity menu.';

  @override
  String get activityTimelineHelp => 'All events in order. Open it from the Activity menu.';

  @override
  String get activityMentionsHelp => 'Who mentioned you and when. Open it from the Activity menu.';

  @override
  String get activityTasksHelp => 'Your tasks and their status. Open it from the Activity menu.';

  @override
  String get activityApprovalsHelp => 'Requests needing your decision. Open it from the Activity menu.';

  @override
  String get activityFilesHelp => 'Recently changed files. Open it from the Activity menu.';

  @override
  String get activityAgentsHelp => 'Status of each agent. Open it from the Activity menu.';

  @override
  String get activityRunsHelp => 'Recent runs and their results. Open it from the Activity menu.';

  @override
  String get activityMessagesHelp => 'Latest team messages. Open it from the Activity menu.';

  @override
  String get activityNotificationsHelp => 'Alerts needing your attention. Open it from the Activity menu.';

  @override
  String get activitySearchHelp => 'Search all activity. Open it from the Activity menu.';

  @override
  String get activitySavedHelp => 'Items you saved to revisit. Open it from the Activity menu.';

  @override
  String get activityHelpHelp => 'Every screen explained in plain language. Open it from the Activity menu.';

  @override
  String get activityAccessibilityHelp => 'Zoom, contrast and screen reader. Open it from the Activity menu.';

  @override
  String get activityDiagnosticsHelp => 'Detailed system health. Open it from the Activity menu.';

  @override
  String get activityAuditLogHelp => 'Who did what and when. Open it from the Activity menu.';

  @override
  String get activityRelayActivityHelp => 'Connection and relay status. Open it from the Activity menu.';

  @override
  String get activityTokenUsageHelp => 'Usage by each agent. Open it from the Activity menu.';

  @override
  String get activityMergeQueueHelp => 'Slices waiting to merge. Open it from the Activity menu.';

  @override
  String get activityGatesHelp => 'Quality gate results. Open it from the Activity menu.';

  @override
  String get activityExportsHelp => 'Export activity and reports. Open it from the Activity menu.';

  @override
  String activityScreenPosition(int index, int total) {
    return 'Screen $index of $total';
  }

  @override
  String get activitySimpleModeSemantics => 'Simple mode';

  @override
  String get activityProModeSemantics => 'Pro mode';

  @override
  String get knowledgeTitle => 'Knowledge & files';

  @override
  String get knowledgeSearchHint => 'Search by name, owner, or task number';

  @override
  String get knowledgeEmpty => 'No files yet';

  @override
  String knowledgeNoResults(String query) {
    return 'No results for "$query"';
  }

  @override
  String get knowledgeClearSearch => 'Clear search';

  @override
  String get knowledgeLoading => 'Loading knowledge…';

  @override
  String knowledgeOffline(String time) {
    return 'Offline — last saved copy from $time';
  }

  @override
  String knowledgeUpdated(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Updated, $count items',
      one: 'Updated, 1 item',
      zero: 'Updated, 0 items',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeReplaced => 'Replaced';

  @override
  String get knowledgeNew => 'New';

  @override
  String knowledgeUploading(int percent) {
    return 'Uploading $percent%';
  }

  @override
  String get knowledgeUploadFailed => 'Upload failed';

  @override
  String get knowledgeDownload => 'Download';

  @override
  String get knowledgeCopyName => 'Copy name';

  @override
  String get knowledgeCopyId => 'Copy ID';

  @override
  String get knowledgeCopied => 'Copied';

  @override
  String get knowledgeNewerVersion => 'This file was replaced by a newer version';

  @override
  String get knowledgeReload => 'Reload';

  @override
  String knowledgeUsage(String used, String total) {
    return '$used of $total';
  }

  @override
  String get knowledgeFilterAll => 'All';
}
