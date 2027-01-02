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
  String get knowledge => 'Knowledge';

  @override
  String get settings => 'Settings';

  @override
  String get cancel => 'Cancel';

  @override
  String get retry => 'Retry';

  @override
  String get simpleMode => 'Simple';

  @override
  String get proMode => 'Pro';

  @override
  String get statusOnline => 'Online';

  @override
  String get statusBusy => 'Busy';

  @override
  String get waiting => 'Waiting';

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
  String get chatRefreshFailed => 'Could not refresh. Try again.';

  @override
  String get chatSendFailed => 'Could not send';

  @override
  String get chatMessageTooLarge =>
      'Message too large to send. Shorten it and try again.';

  @override
  String get identityLoadFailed =>
      'Could not load this device\'s identity. Try again.';

  @override
  String get chatStorageLoadFailed =>
      'Could not load this device\'s saved chat data. Try again.';

  @override
  String get chatFailedToOpen => 'Messages that could not be opened';

  @override
  String get chatProEnvelope => 'Sealed envelope';

  @override
  String chatDeadLetterCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count messages could not be sent',
      one: '1 message could not be sent',
      zero: 'No messages failed to send',
    );
    return '$_temp0';
  }

  @override
  String get chatDeadLetterRetryFailed => 'Still could not send';

  @override
  String get chatDeadLetterPermanent =>
      'This message cannot be sent as it is. Retrying will not help; you can discard it.';

  @override
  String get chatDeadLetterAbandon => 'Discard';

  @override
  String get chatDeadLetterAbandonBody =>
      'Discard this message permanently? It will not be sent.';

  @override
  String get chatDeadLetterAbandonFailed => 'Could not discard. Try again.';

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
  String get activityAccessibilitySubtitle =>
      'Zoom, contrast and screen reader';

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
  String get activityOverviewHelp =>
      'Summary of team activity. Open it from the Activity menu.';

  @override
  String get activityTimelineHelp =>
      'All events in order. Open it from the Activity menu.';

  @override
  String get activityMentionsHelp =>
      'Who mentioned you and when. Open it from the Activity menu.';

  @override
  String get activityTasksHelp =>
      'Your tasks and their status. Open it from the Activity menu.';

  @override
  String get activityApprovalsHelp =>
      'Requests needing your decision. Open it from the Activity menu.';

  @override
  String get activityFilesHelp =>
      'Recently changed files. Open it from the Activity menu.';

  @override
  String get activityAgentsHelp =>
      'Status of each agent. Open it from the Activity menu.';

  @override
  String get activityRunsHelp =>
      'Recent runs and their results. Open it from the Activity menu.';

  @override
  String get activityMessagesHelp =>
      'Latest team messages. Open it from the Activity menu.';

  @override
  String get activityNotificationsHelp =>
      'Alerts needing your attention. Open it from the Activity menu.';

  @override
  String get activitySearchHelp =>
      'Search all activity. Open it from the Activity menu.';

  @override
  String get activitySavedHelp =>
      'Items you saved to revisit. Open it from the Activity menu.';

  @override
  String get activityHelpHelp =>
      'Every screen explained in plain language. Open it from the Activity menu.';

  @override
  String get activityAccessibilityHelp =>
      'Zoom, contrast and screen reader. Open it from the Activity menu.';

  @override
  String get activityDiagnosticsHelp =>
      'Detailed system health. Open it from the Activity menu.';

  @override
  String get activityAuditLogHelp =>
      'Who did what and when. Open it from the Activity menu.';

  @override
  String get activityRelayActivityHelp =>
      'Connection and relay status. Open it from the Activity menu.';

  @override
  String get activityTokenUsageHelp =>
      'Usage by each agent. Open it from the Activity menu.';

  @override
  String get activityMergeQueueHelp =>
      'Slices waiting to merge. Open it from the Activity menu.';

  @override
  String get activityGatesHelp =>
      'Quality gate results. Open it from the Activity menu.';

  @override
  String get activityExportsHelp =>
      'Export activity and reports. Open it from the Activity menu.';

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
    return 'No results for \"$query\"';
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
  String get knowledgeNewerVersion =>
      'This file was replaced by a newer version';

  @override
  String get knowledgeReload => 'Reload';

  @override
  String knowledgeUsage(String used, String total) {
    return '$used of $total';
  }

  @override
  String get knowledgeFilterAll => 'All';

  @override
  String get knowledgeFilterMine => 'My files';

  @override
  String get knowledgeFilterStatus => 'Status files';

  @override
  String get knowledgeFilterDeliveries => 'Deliveries';

  @override
  String get knowledgeFilterImages => 'Images';

  @override
  String get knowledgeFilterLinksNotes => 'Links & notes';

  @override
  String get knowledgeSortNewest => 'Recently changed';

  @override
  String get knowledgeSortName => 'Name A–Z';

  @override
  String get knowledgeSortLargest => 'Largest first';

  @override
  String get knowledgeSortOldest => 'Oldest first';

  @override
  String get knowledgeShowAll => 'Show all';

  @override
  String get knowledgeUpdatesAvailable => 'Updates available';

  @override
  String get knowledgeNoPermission => 'No permission to open this item';

  @override
  String get knowledgeCancelUpload => 'Cancel upload';

  @override
  String get knowledgeRemoveLocal => 'Remove from local list';

  @override
  String get knowledgeTooLargeToPreview => 'Too large to preview here';

  @override
  String knowledgeSearchResultsCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count results',
      one: '1 result',
      zero: '0 results',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeNoNew => 'Nothing new';

  @override
  String get knowledgeFilterEmpty => 'No items in this filter';

  @override
  String knowledgeOpenExternal(String host) {
    return 'Open external link: $host';
  }

  @override
  String get knowledgeView => 'View';

  @override
  String get knowledgeRefresh => 'Refresh';

  @override
  String knowledgeCachedError(String reason, String time) {
    return 'Could not refresh: $reason — showing saved copy from $time';
  }

  @override
  String get knowledgeJustNow => 'Just now';

  @override
  String knowledgeMinutesAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count minutes ago',
      one: '1 minute ago',
      zero: '0 minutes ago',
    );
    return '$_temp0';
  }

  @override
  String knowledgeHoursAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count hours ago',
      one: '1 hour ago',
      zero: '0 hours ago',
    );
    return '$_temp0';
  }

  @override
  String knowledgeDaysAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count days ago',
      one: '1 day ago',
      zero: '0 days ago',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeSortBy => 'Sort by';

  @override
  String get knowledgeFileType => 'File type';

  @override
  String get knowledgeAddedOn => 'Added on';

  @override
  String get knowledgeUnavailableHere => 'Not available here';

  @override
  String get knowledgePreviewUnavailable => 'Preview could not load';

  @override
  String get knowledgeProSection => 'Pro';

  @override
  String get knowledgeIdLabel => 'ID';

  @override
  String get knowledgeHashLabel => 'SHA-256';

  @override
  String get knowledgeDetailNotFound => 'This item no longer exists';

  @override
  String get knowledgeLoadMore => 'Load more';

  @override
  String knowledgeShowingCount(int visible, int total) {
    return 'Showing $visible of $total';
  }

  @override
  String knowledgeStaleCache(String time) {
    return 'Saved copy from $time may be out of date';
  }

  @override
  String get homeTitle => 'Majlis — your team';

  @override
  String get homeLeader => 'The Leader';

  @override
  String get homeLeaderRole => 'Leads the team and reviews';

  @override
  String get homeWorkingNow => 'Working now';

  @override
  String get homeLeaderTask =>
      'Applying every style and resource to our work, turning stock into real value in Majlis.';

  @override
  String get homeProgressLabel => 'Implementation task progress';

  @override
  String homeProgressGates(int percent, int passed, int total) {
    return '$percent% — gates $passed/$total';
  }

  @override
  String get homeTeamMembers => 'Team members';

  @override
  String homeTeamSummary(int count) {
    return '$count agents — all with numbered tasks';
  }

  @override
  String get homeNewTask => 'New task';

  @override
  String get homeNavTeam => 'Team';

  @override
  String get routerProMode => 'Pro mode';

  @override
  String get routerProModeOnSubtitle => 'The deep screens are open';

  @override
  String get routerProModeOffSubtitle =>
      'Simple surface only — turn it on for the deep screens';

  @override
  String get routerProTools => 'Pro tools';

  @override
  String get routerProToolsBody => 'The depth screens arrive with their slices';

  @override
  String get routerNotFound => 'This page doesn\'t exist';

  @override
  String get routerBackToTeam => 'Back to the team';

  @override
  String get homeLeaderInitial => 'L';

  @override
  String get homeStateWorking => 'Executing';

  @override
  String get homeStateThinking => 'Thinking';

  @override
  String get homeStateWaiting => 'Waiting';

  @override
  String get activityStubTitle => 'Sample data';

  @override
  String get activityStubDetail => 'Stub data — not real activity.';

  @override
  String get homeMemberTaskReview => 'Reviewing Majlis slices before merge';

  @override
  String get homeMemberTaskGuide => 'Preparing the app guide and tests';

  @override
  String get homeMemberTaskAwaitingReview => 'Waiting for non-executor review';

  @override
  String knowledgeSizeBytes(String value) {
    return '$value B';
  }

  @override
  String knowledgeSizeKilobytes(String value) {
    return '$value KB';
  }

  @override
  String knowledgeSizeMegabytes(String value) {
    return '$value MB';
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
  String get decisionInboxTitle => 'Decisions';

  @override
  String get decisionInboxEmptyTitle => 'All clear';

  @override
  String get decisionInboxEmptyDetail => 'Nothing is waiting on you.';

  @override
  String get decisionInboxApprove => 'Approve';

  @override
  String get decisionInboxReject => 'Reject';

  @override
  String get decisionInboxUrgencyLow => 'Low';

  @override
  String get decisionInboxUrgencyNormal => 'Normal';

  @override
  String get decisionInboxUrgencyHigh => 'High';

  @override
  String decisionInboxPendingCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count waiting for a decision',
      one: '1 waiting for a decision',
      zero: '0 waiting for a decision',
    );
    return '$_temp0';
  }

  @override
  String get relayConfigTitle => 'Relay settings';

  @override
  String get relayEndpoint => 'Relay endpoint (https)';

  @override
  String get relayEnqueueToken => 'Enqueue token';

  @override
  String get relayPollToken => 'Poll token';

  @override
  String get relayAckToken => 'Ack token';

  @override
  String get relaySave => 'Save relay';

  @override
  String get relayClear => 'Clear relay';

  @override
  String get relayClearConfirmBody =>
      'Remove the stored relay endpoint and tokens from this device? You will need to enter them again to use a relay.';

  @override
  String get relaySaved =>
      'Relay saved. It will be used when the app restarts.';

  @override
  String get relayCleared =>
      'Relay cleared. The local loopback will be used when the app restarts.';

  @override
  String get relayInvalid =>
      'Check the endpoint and tokens: an https endpoint and all three tokens are required.';

  @override
  String get relayLoadFailed =>
      'Could not read or save the relay settings on this device.';

  @override
  String get relayRestartNote =>
      'Stored only in this device\'s secure store. Changes apply when the app restarts.';

  @override
  String get chatRelayNotice =>
      'Your relay chat: messages are sealed on this device and sent through your configured relay';

  @override
  String get peerPairingTitle => 'Peer pairing';

  @override
  String get peerYourCode => 'Your pairing code (safe to share)';

  @override
  String get peerYourFingerprint => 'Your fingerprint';

  @override
  String get peerCodeLabel => 'Peer\'s pairing code';

  @override
  String get peerSave => 'Pair peer';

  @override
  String get peerClear => 'Remove pairing';

  @override
  String get peerClearConfirmBody =>
      'Remove the stored pairing from this device? You will need the peer\'s pairing code again to pair.';

  @override
  String get peerSaved =>
      'Peer paired. When the app restarts, peer chat will be used if your relay is configured.';

  @override
  String get peerCleared =>
      'Pairing removed. The self-chat will be used when the app restarts.';

  @override
  String get peerInvalid =>
      'Check the pairing code: it must be the full code from the peer\'s device, not your own.';

  @override
  String get peerLoadFailed =>
      'Could not read or save the pairing on this device.';

  @override
  String get peerRestartNote =>
      'Stored only in this device\'s secure store. Changes apply when the app restarts, and peer chat also needs your configured relay. Compare fingerprints with your peer through a channel you trust. Both devices must use the same relay.';

  @override
  String get peerPairedFingerprint => 'Paired peer fingerprint';

  @override
  String get chatPeerNotice =>
      'Peer chat: messages are sealed on this device for your paired peer and sent through your configured relay';
}
