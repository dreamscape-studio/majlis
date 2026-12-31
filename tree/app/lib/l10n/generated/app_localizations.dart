import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import 'package:material_ui/material_ui.dart' show GlobalMaterialLocalizations;
import 'package:intl/intl.dart' as intl;

import 'app_localizations_ar.dart';
import 'app_localizations_de.dart';
import 'app_localizations_en.dart';
import 'app_localizations_es.dart';
import 'app_localizations_fa.dart';
import 'app_localizations_fr.dart';
import 'app_localizations_hi.dart';
import 'app_localizations_it.dart';
import 'app_localizations_ja.dart';
import 'app_localizations_pt.dart';
import 'app_localizations_ru.dart';
import 'app_localizations_tr.dart';
import 'app_localizations_ur.dart';
import 'app_localizations_zh.dart';

// ignore_for_file: type=lint

/// Callers can lookup localized strings with an instance of AppLocalizations
/// returned by `AppLocalizations.of(context)`.
///
/// Applications need to include `AppLocalizations.delegate()` in their app's
/// `localizationDelegates` list, and the locales they support in the app's
/// `supportedLocales` list. For example:
///
/// ```dart
/// import 'generated/app_localizations.dart';
///
/// return MaterialApp(
///   localizationsDelegates: AppLocalizations.localizationsDelegates,
///   supportedLocales: AppLocalizations.supportedLocales,
///   home: MyApplicationHome(),
/// );
/// ```
///
/// ## Update pubspec.yaml
///
/// Please make sure to update your pubspec.yaml to include the following
/// packages:
///
/// ```yaml
/// dependencies:
///   # Internationalization support.
///   flutter_localizations:
///     sdk: flutter
///   intl: any # Use the pinned version from flutter_localizations
///
///   # Rest of dependencies
/// ```
///
/// ## iOS Applications
///
/// iOS applications define key application metadata, including supported
/// locales, in an Info.plist file that is built into the application bundle.
/// To configure the locales supported by your app, you’ll need to edit this
/// file.
///
/// First, open your project’s ios/Runner.xcworkspace Xcode workspace file.
/// Then, in the Project Navigator, open the Info.plist file under the Runner
/// project’s Runner folder.
///
/// Next, select the Information Property List item, select Add Item from the
/// Editor menu, then select Localizations from the pop-up menu.
///
/// Select and expand the newly-created Localizations item then, for each
/// locale your application supports, add a new item and select the locale
/// you wish to add from the pop-up menu in the Value field. This list should
/// be consistent with the languages listed in the AppLocalizations.supportedLocales
/// property.
abstract class AppLocalizations {
  AppLocalizations(String locale)
    : localeName = intl.Intl.canonicalizedLocale(locale.toString());

  final String localeName;

  static AppLocalizations of(BuildContext context) {
    return Localizations.of<AppLocalizations>(context, AppLocalizations)!;
  }

  static const LocalizationsDelegate<AppLocalizations> delegate =
      _AppLocalizationsDelegate();

  /// A list of this localizations delegate along with the default localizations
  /// delegates.
  ///
  /// Returns a list of localizations delegates containing this delegate along with
  /// GlobalMaterialLocalizations.delegates.
  ///
  /// Additional delegates can be added by appending to this list in
  /// MaterialApp. This list does not have to be used at all if a custom list
  /// of delegates is preferred or required.
  static const List<LocalizationsDelegate<dynamic>> localizationsDelegates =
      <LocalizationsDelegate<dynamic>>[
        delegate,
        ...GlobalMaterialLocalizations.delegates,
      ];

  /// A list of this localizations delegate's supported locales.
  static const List<Locale> supportedLocales = <Locale>[
    Locale('ar'),
    Locale('de'),
    Locale('en'),
    Locale('es'),
    Locale('fa'),
    Locale('fr'),
    Locale('hi'),
    Locale('it'),
    Locale('ja'),
    Locale('pt'),
    Locale('ru'),
    Locale('tr'),
    Locale('ur'),
    Locale('zh'),
  ];

  /// No description provided for @appName.
  ///
  /// In en, this message translates to:
  /// **'Majlis'**
  String get appName;

  /// No description provided for @home.
  ///
  /// In en, this message translates to:
  /// **'Home'**
  String get home;

  /// No description provided for @agents.
  ///
  /// In en, this message translates to:
  /// **'Agents'**
  String get agents;

  /// No description provided for @tasks.
  ///
  /// In en, this message translates to:
  /// **'Tasks'**
  String get tasks;

  /// No description provided for @knowledge.
  ///
  /// In en, this message translates to:
  /// **'Knowledge'**
  String get knowledge;

  /// No description provided for @settings.
  ///
  /// In en, this message translates to:
  /// **'Settings'**
  String get settings;

  /// No description provided for @ambassador.
  ///
  /// In en, this message translates to:
  /// **'Ambassador'**
  String get ambassador;

  /// No description provided for @addAgent.
  ///
  /// In en, this message translates to:
  /// **'Add agent'**
  String get addAgent;

  /// No description provided for @search.
  ///
  /// In en, this message translates to:
  /// **'Search'**
  String get search;

  /// No description provided for @save.
  ///
  /// In en, this message translates to:
  /// **'Save'**
  String get save;

  /// No description provided for @cancel.
  ///
  /// In en, this message translates to:
  /// **'Cancel'**
  String get cancel;

  /// No description provided for @delete.
  ///
  /// In en, this message translates to:
  /// **'Delete'**
  String get delete;

  /// No description provided for @edit.
  ///
  /// In en, this message translates to:
  /// **'Edit'**
  String get edit;

  /// No description provided for @done.
  ///
  /// In en, this message translates to:
  /// **'Done'**
  String get done;

  /// No description provided for @back.
  ///
  /// In en, this message translates to:
  /// **'Back'**
  String get back;

  /// No description provided for @next.
  ///
  /// In en, this message translates to:
  /// **'Next'**
  String get next;

  /// No description provided for @loading.
  ///
  /// In en, this message translates to:
  /// **'Loading…'**
  String get loading;

  /// No description provided for @errorGeneric.
  ///
  /// In en, this message translates to:
  /// **'Something went wrong'**
  String get errorGeneric;

  /// No description provided for @emptyState.
  ///
  /// In en, this message translates to:
  /// **'Nothing here yet'**
  String get emptyState;

  /// No description provided for @retry.
  ///
  /// In en, this message translates to:
  /// **'Retry'**
  String get retry;

  /// No description provided for @signIn.
  ///
  /// In en, this message translates to:
  /// **'Sign in'**
  String get signIn;

  /// No description provided for @signOut.
  ///
  /// In en, this message translates to:
  /// **'Sign out'**
  String get signOut;

  /// No description provided for @profile.
  ///
  /// In en, this message translates to:
  /// **'Profile'**
  String get profile;

  /// No description provided for @notifications.
  ///
  /// In en, this message translates to:
  /// **'Notifications'**
  String get notifications;

  /// No description provided for @language.
  ///
  /// In en, this message translates to:
  /// **'Language'**
  String get language;

  /// No description provided for @theme.
  ///
  /// In en, this message translates to:
  /// **'Theme'**
  String get theme;

  /// No description provided for @simpleMode.
  ///
  /// In en, this message translates to:
  /// **'Simple'**
  String get simpleMode;

  /// No description provided for @proMode.
  ///
  /// In en, this message translates to:
  /// **'Pro'**
  String get proMode;

  /// No description provided for @statusOnline.
  ///
  /// In en, this message translates to:
  /// **'Online'**
  String get statusOnline;

  /// No description provided for @statusOffline.
  ///
  /// In en, this message translates to:
  /// **'Offline'**
  String get statusOffline;

  /// No description provided for @statusBusy.
  ///
  /// In en, this message translates to:
  /// **'Busy'**
  String get statusBusy;

  /// No description provided for @waiting.
  ///
  /// In en, this message translates to:
  /// **'Waiting'**
  String get waiting;

  /// No description provided for @connected.
  ///
  /// In en, this message translates to:
  /// **'Connected'**
  String get connected;

  /// No description provided for @disconnected.
  ///
  /// In en, this message translates to:
  /// **'Disconnected'**
  String get disconnected;

  /// No description provided for @confirm.
  ///
  /// In en, this message translates to:
  /// **'Confirm'**
  String get confirm;

  /// No description provided for @close.
  ///
  /// In en, this message translates to:
  /// **'Close'**
  String get close;

  /// No description provided for @help.
  ///
  /// In en, this message translates to:
  /// **'Help'**
  String get help;

  /// No description provided for @about.
  ///
  /// In en, this message translates to:
  /// **'About'**
  String get about;

  /// App version label
  ///
  /// In en, this message translates to:
  /// **'Version {version}'**
  String version(String version);

  /// Greeting with the signed-in user's name
  ///
  /// In en, this message translates to:
  /// **'Welcome, {name}'**
  String welcomeUser(String name);

  /// Number of tasks, ICU plural
  ///
  /// In en, this message translates to:
  /// **'{count, plural, =0{No tasks} =1{1 task} one{1 task} other{{count} tasks}}'**
  String taskCount(int count);

  /// No description provided for @chatTitle.
  ///
  /// In en, this message translates to:
  /// **'Chat'**
  String get chatTitle;

  /// No description provided for @chatMessages.
  ///
  /// In en, this message translates to:
  /// **'Messages'**
  String get chatMessages;

  /// No description provided for @chatLoopbackNotice.
  ///
  /// In en, this message translates to:
  /// **'Local loopback chat: messages are sealed and opened on this device via the local relay'**
  String get chatLoopbackNotice;

  /// No description provided for @chatEmpty.
  ///
  /// In en, this message translates to:
  /// **'No messages yet — write the first one'**
  String get chatEmpty;

  /// No description provided for @chatComposeHint.
  ///
  /// In en, this message translates to:
  /// **'Write a message…'**
  String get chatComposeHint;

  /// No description provided for @chatSend.
  ///
  /// In en, this message translates to:
  /// **'Send'**
  String get chatSend;

  /// No description provided for @chatRefresh.
  ///
  /// In en, this message translates to:
  /// **'Refresh'**
  String get chatRefresh;

  /// No description provided for @chatSendFailed.
  ///
  /// In en, this message translates to:
  /// **'Could not send'**
  String get chatSendFailed;

  /// No description provided for @chatFailedToOpen.
  ///
  /// In en, this message translates to:
  /// **'Messages that could not be opened'**
  String get chatFailedToOpen;

  /// No description provided for @chatProEnvelope.
  ///
  /// In en, this message translates to:
  /// **'Sealed envelope'**
  String get chatProEnvelope;

  /// No description provided for @activityTitle.
  ///
  /// In en, this message translates to:
  /// **'Activity'**
  String get activityTitle;

  /// No description provided for @activityEmpty.
  ///
  /// In en, this message translates to:
  /// **'No activity here yet'**
  String get activityEmpty;

  /// Activity load failure with error detail
  ///
  /// In en, this message translates to:
  /// **'An error occurred: {error}'**
  String activityError(String error);

  /// No description provided for @activityOverviewTitle.
  ///
  /// In en, this message translates to:
  /// **'Overview'**
  String get activityOverviewTitle;

  /// No description provided for @activityTimelineTitle.
  ///
  /// In en, this message translates to:
  /// **'Timeline'**
  String get activityTimelineTitle;

  /// No description provided for @activityMentionsTitle.
  ///
  /// In en, this message translates to:
  /// **'Mentions'**
  String get activityMentionsTitle;

  /// No description provided for @activityTasksTitle.
  ///
  /// In en, this message translates to:
  /// **'Tasks'**
  String get activityTasksTitle;

  /// No description provided for @activityApprovalsTitle.
  ///
  /// In en, this message translates to:
  /// **'Approvals'**
  String get activityApprovalsTitle;

  /// No description provided for @activityFilesTitle.
  ///
  /// In en, this message translates to:
  /// **'Files'**
  String get activityFilesTitle;

  /// No description provided for @activityAgentsTitle.
  ///
  /// In en, this message translates to:
  /// **'Agents'**
  String get activityAgentsTitle;

  /// No description provided for @activityRunsTitle.
  ///
  /// In en, this message translates to:
  /// **'Runs'**
  String get activityRunsTitle;

  /// No description provided for @activityMessagesTitle.
  ///
  /// In en, this message translates to:
  /// **'Messages'**
  String get activityMessagesTitle;

  /// No description provided for @activityNotificationsTitle.
  ///
  /// In en, this message translates to:
  /// **'Notifications'**
  String get activityNotificationsTitle;

  /// No description provided for @activitySearchTitle.
  ///
  /// In en, this message translates to:
  /// **'Search activity'**
  String get activitySearchTitle;

  /// No description provided for @activitySavedTitle.
  ///
  /// In en, this message translates to:
  /// **'Saved'**
  String get activitySavedTitle;

  /// No description provided for @activityHelpTitle.
  ///
  /// In en, this message translates to:
  /// **'Help'**
  String get activityHelpTitle;

  /// No description provided for @activityAccessibilityTitle.
  ///
  /// In en, this message translates to:
  /// **'Accessibility'**
  String get activityAccessibilityTitle;

  /// No description provided for @activityDiagnosticsTitle.
  ///
  /// In en, this message translates to:
  /// **'Diagnostics'**
  String get activityDiagnosticsTitle;

  /// No description provided for @activityAuditLogTitle.
  ///
  /// In en, this message translates to:
  /// **'Audit log'**
  String get activityAuditLogTitle;

  /// No description provided for @activityRelayActivityTitle.
  ///
  /// In en, this message translates to:
  /// **'Relay activity'**
  String get activityRelayActivityTitle;

  /// No description provided for @activityTokenUsageTitle.
  ///
  /// In en, this message translates to:
  /// **'Token usage'**
  String get activityTokenUsageTitle;

  /// No description provided for @activityMergeQueueTitle.
  ///
  /// In en, this message translates to:
  /// **'Merge queue'**
  String get activityMergeQueueTitle;

  /// No description provided for @activityGatesTitle.
  ///
  /// In en, this message translates to:
  /// **'Gates'**
  String get activityGatesTitle;

  /// No description provided for @activityExportsTitle.
  ///
  /// In en, this message translates to:
  /// **'Exports'**
  String get activityExportsTitle;

  /// No description provided for @activityOverviewSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Summary of team activity'**
  String get activityOverviewSubtitle;

  /// No description provided for @activityTimelineSubtitle.
  ///
  /// In en, this message translates to:
  /// **'All events in order'**
  String get activityTimelineSubtitle;

  /// No description provided for @activityMentionsSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Who mentioned you and when'**
  String get activityMentionsSubtitle;

  /// No description provided for @activityTasksSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Your tasks and their status'**
  String get activityTasksSubtitle;

  /// No description provided for @activityApprovalsSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Requests needing your decision'**
  String get activityApprovalsSubtitle;

  /// No description provided for @activityFilesSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Recently changed files'**
  String get activityFilesSubtitle;

  /// No description provided for @activityAgentsSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Status of each agent'**
  String get activityAgentsSubtitle;

  /// No description provided for @activityRunsSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Recent runs and their results'**
  String get activityRunsSubtitle;

  /// No description provided for @activityMessagesSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Latest team messages'**
  String get activityMessagesSubtitle;

  /// No description provided for @activityNotificationsSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Alerts needing your attention'**
  String get activityNotificationsSubtitle;

  /// No description provided for @activitySearchSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Search all activity'**
  String get activitySearchSubtitle;

  /// No description provided for @activitySavedSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Items you saved to revisit'**
  String get activitySavedSubtitle;

  /// No description provided for @activityHelpSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Every screen explained in plain language'**
  String get activityHelpSubtitle;

  /// No description provided for @activityAccessibilitySubtitle.
  ///
  /// In en, this message translates to:
  /// **'Zoom, contrast and screen reader'**
  String get activityAccessibilitySubtitle;

  /// No description provided for @activityDiagnosticsSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Detailed system health'**
  String get activityDiagnosticsSubtitle;

  /// No description provided for @activityAuditLogSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Who did what and when'**
  String get activityAuditLogSubtitle;

  /// No description provided for @activityRelayActivitySubtitle.
  ///
  /// In en, this message translates to:
  /// **'Connection and relay status'**
  String get activityRelayActivitySubtitle;

  /// No description provided for @activityTokenUsageSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Usage by each agent'**
  String get activityTokenUsageSubtitle;

  /// No description provided for @activityMergeQueueSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Slices waiting to merge'**
  String get activityMergeQueueSubtitle;

  /// No description provided for @activityGatesSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Quality gate results'**
  String get activityGatesSubtitle;

  /// No description provided for @activityExportsSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Export activity and reports'**
  String get activityExportsSubtitle;

  /// No description provided for @activityOverviewHelp.
  ///
  /// In en, this message translates to:
  /// **'Summary of team activity. Open it from the Activity menu.'**
  String get activityOverviewHelp;

  /// No description provided for @activityTimelineHelp.
  ///
  /// In en, this message translates to:
  /// **'All events in order. Open it from the Activity menu.'**
  String get activityTimelineHelp;

  /// No description provided for @activityMentionsHelp.
  ///
  /// In en, this message translates to:
  /// **'Who mentioned you and when. Open it from the Activity menu.'**
  String get activityMentionsHelp;

  /// No description provided for @activityTasksHelp.
  ///
  /// In en, this message translates to:
  /// **'Your tasks and their status. Open it from the Activity menu.'**
  String get activityTasksHelp;

  /// No description provided for @activityApprovalsHelp.
  ///
  /// In en, this message translates to:
  /// **'Requests needing your decision. Open it from the Activity menu.'**
  String get activityApprovalsHelp;

  /// No description provided for @activityFilesHelp.
  ///
  /// In en, this message translates to:
  /// **'Recently changed files. Open it from the Activity menu.'**
  String get activityFilesHelp;

  /// No description provided for @activityAgentsHelp.
  ///
  /// In en, this message translates to:
  /// **'Status of each agent. Open it from the Activity menu.'**
  String get activityAgentsHelp;

  /// No description provided for @activityRunsHelp.
  ///
  /// In en, this message translates to:
  /// **'Recent runs and their results. Open it from the Activity menu.'**
  String get activityRunsHelp;

  /// No description provided for @activityMessagesHelp.
  ///
  /// In en, this message translates to:
  /// **'Latest team messages. Open it from the Activity menu.'**
  String get activityMessagesHelp;

  /// No description provided for @activityNotificationsHelp.
  ///
  /// In en, this message translates to:
  /// **'Alerts needing your attention. Open it from the Activity menu.'**
  String get activityNotificationsHelp;

  /// No description provided for @activitySearchHelp.
  ///
  /// In en, this message translates to:
  /// **'Search all activity. Open it from the Activity menu.'**
  String get activitySearchHelp;

  /// No description provided for @activitySavedHelp.
  ///
  /// In en, this message translates to:
  /// **'Items you saved to revisit. Open it from the Activity menu.'**
  String get activitySavedHelp;

  /// No description provided for @activityHelpHelp.
  ///
  /// In en, this message translates to:
  /// **'Every screen explained in plain language. Open it from the Activity menu.'**
  String get activityHelpHelp;

  /// No description provided for @activityAccessibilityHelp.
  ///
  /// In en, this message translates to:
  /// **'Zoom, contrast and screen reader. Open it from the Activity menu.'**
  String get activityAccessibilityHelp;

  /// No description provided for @activityDiagnosticsHelp.
  ///
  /// In en, this message translates to:
  /// **'Detailed system health. Open it from the Activity menu.'**
  String get activityDiagnosticsHelp;

  /// No description provided for @activityAuditLogHelp.
  ///
  /// In en, this message translates to:
  /// **'Who did what and when. Open it from the Activity menu.'**
  String get activityAuditLogHelp;

  /// No description provided for @activityRelayActivityHelp.
  ///
  /// In en, this message translates to:
  /// **'Connection and relay status. Open it from the Activity menu.'**
  String get activityRelayActivityHelp;

  /// No description provided for @activityTokenUsageHelp.
  ///
  /// In en, this message translates to:
  /// **'Usage by each agent. Open it from the Activity menu.'**
  String get activityTokenUsageHelp;

  /// No description provided for @activityMergeQueueHelp.
  ///
  /// In en, this message translates to:
  /// **'Slices waiting to merge. Open it from the Activity menu.'**
  String get activityMergeQueueHelp;

  /// No description provided for @activityGatesHelp.
  ///
  /// In en, this message translates to:
  /// **'Quality gate results. Open it from the Activity menu.'**
  String get activityGatesHelp;

  /// No description provided for @activityExportsHelp.
  ///
  /// In en, this message translates to:
  /// **'Export activity and reports. Open it from the Activity menu.'**
  String get activityExportsHelp;

  /// Accessibility semantics: screen position in the Activity catalog
  ///
  /// In en, this message translates to:
  /// **'Screen {index} of {total}'**
  String activityScreenPosition(int index, int total);

  /// No description provided for @activitySimpleModeSemantics.
  ///
  /// In en, this message translates to:
  /// **'Simple mode'**
  String get activitySimpleModeSemantics;

  /// No description provided for @activityProModeSemantics.
  ///
  /// In en, this message translates to:
  /// **'Pro mode'**
  String get activityProModeSemantics;

  /// No description provided for @knowledgeTitle.
  ///
  /// In en, this message translates to:
  /// **'Knowledge & files'**
  String get knowledgeTitle;

  /// No description provided for @knowledgeSearchHint.
  ///
  /// In en, this message translates to:
  /// **'Search by name, owner, or task number'**
  String get knowledgeSearchHint;

  /// No description provided for @knowledgeEmpty.
  ///
  /// In en, this message translates to:
  /// **'No files yet'**
  String get knowledgeEmpty;

  /// Knowledge strings slice 1: knowledgeNoResults
  ///
  /// In en, this message translates to:
  /// **'No results for "{query}"'**
  String knowledgeNoResults(String query);

  /// No description provided for @knowledgeClearSearch.
  ///
  /// In en, this message translates to:
  /// **'Clear search'**
  String get knowledgeClearSearch;

  /// No description provided for @knowledgeLoading.
  ///
  /// In en, this message translates to:
  /// **'Loading knowledge…'**
  String get knowledgeLoading;

  /// Knowledge strings slice 1: knowledgeOffline
  ///
  /// In en, this message translates to:
  /// **'Offline — last saved copy from {time}'**
  String knowledgeOffline(String time);

  /// Knowledge strings slice 1: knowledgeUpdated
  ///
  /// In en, this message translates to:
  /// **'{count, plural, =0{Updated, 0 items} =1{Updated, 1 item} one{Updated, 1 item} other{Updated, {count} items}}'**
  String knowledgeUpdated(int count);

  /// No description provided for @knowledgeReplaced.
  ///
  /// In en, this message translates to:
  /// **'Replaced'**
  String get knowledgeReplaced;

  /// No description provided for @knowledgeNew.
  ///
  /// In en, this message translates to:
  /// **'New'**
  String get knowledgeNew;

  /// Knowledge strings slice 1: knowledgeUploading
  ///
  /// In en, this message translates to:
  /// **'Uploading {percent}%'**
  String knowledgeUploading(int percent);

  /// No description provided for @knowledgeUploadFailed.
  ///
  /// In en, this message translates to:
  /// **'Upload failed'**
  String get knowledgeUploadFailed;

  /// No description provided for @knowledgeDownload.
  ///
  /// In en, this message translates to:
  /// **'Download'**
  String get knowledgeDownload;

  /// No description provided for @knowledgeCopyName.
  ///
  /// In en, this message translates to:
  /// **'Copy name'**
  String get knowledgeCopyName;

  /// No description provided for @knowledgeCopyId.
  ///
  /// In en, this message translates to:
  /// **'Copy ID'**
  String get knowledgeCopyId;

  /// No description provided for @knowledgeCopied.
  ///
  /// In en, this message translates to:
  /// **'Copied'**
  String get knowledgeCopied;

  /// No description provided for @knowledgeNewerVersion.
  ///
  /// In en, this message translates to:
  /// **'This file was replaced by a newer version'**
  String get knowledgeNewerVersion;

  /// No description provided for @knowledgeReload.
  ///
  /// In en, this message translates to:
  /// **'Reload'**
  String get knowledgeReload;

  /// Knowledge strings slice 1: knowledgeUsage
  ///
  /// In en, this message translates to:
  /// **'{used} of {total}'**
  String knowledgeUsage(String used, String total);

  /// No description provided for @knowledgeFilterAll.
  ///
  /// In en, this message translates to:
  /// **'All'**
  String get knowledgeFilterAll;

  /// No description provided for @knowledgeFilterMine.
  ///
  /// In en, this message translates to:
  /// **'My files'**
  String get knowledgeFilterMine;

  /// No description provided for @knowledgeFilterStatus.
  ///
  /// In en, this message translates to:
  /// **'Status files'**
  String get knowledgeFilterStatus;

  /// No description provided for @knowledgeFilterDeliveries.
  ///
  /// In en, this message translates to:
  /// **'Deliveries'**
  String get knowledgeFilterDeliveries;

  /// No description provided for @knowledgeFilterImages.
  ///
  /// In en, this message translates to:
  /// **'Images'**
  String get knowledgeFilterImages;

  /// No description provided for @knowledgeFilterLinksNotes.
  ///
  /// In en, this message translates to:
  /// **'Links & notes'**
  String get knowledgeFilterLinksNotes;

  /// No description provided for @knowledgeSortNewest.
  ///
  /// In en, this message translates to:
  /// **'Recently changed'**
  String get knowledgeSortNewest;

  /// No description provided for @knowledgeSortName.
  ///
  /// In en, this message translates to:
  /// **'Name A–Z'**
  String get knowledgeSortName;

  /// No description provided for @knowledgeSortLargest.
  ///
  /// In en, this message translates to:
  /// **'Largest first'**
  String get knowledgeSortLargest;

  /// No description provided for @knowledgeSortOldest.
  ///
  /// In en, this message translates to:
  /// **'Oldest first'**
  String get knowledgeSortOldest;

  /// No description provided for @knowledgeShowAll.
  ///
  /// In en, this message translates to:
  /// **'Show all'**
  String get knowledgeShowAll;

  /// No description provided for @knowledgeUpdatesAvailable.
  ///
  /// In en, this message translates to:
  /// **'Updates available'**
  String get knowledgeUpdatesAvailable;

  /// No description provided for @knowledgeNoPermission.
  ///
  /// In en, this message translates to:
  /// **'No permission to open this item'**
  String get knowledgeNoPermission;

  /// No description provided for @knowledgeCancelUpload.
  ///
  /// In en, this message translates to:
  /// **'Cancel upload'**
  String get knowledgeCancelUpload;

  /// No description provided for @knowledgeRemoveLocal.
  ///
  /// In en, this message translates to:
  /// **'Remove from local list'**
  String get knowledgeRemoveLocal;

  /// No description provided for @knowledgeTooLargeToPreview.
  ///
  /// In en, this message translates to:
  /// **'Too large to preview here'**
  String get knowledgeTooLargeToPreview;

  /// Knowledge strings slice 2: knowledgeSearchResultsCount
  ///
  /// In en, this message translates to:
  /// **'{count, plural, =0{0 results} =1{1 result} one{1 result} other{{count} results}}'**
  String knowledgeSearchResultsCount(int count);

  /// No description provided for @knowledgeNoNew.
  ///
  /// In en, this message translates to:
  /// **'Nothing new'**
  String get knowledgeNoNew;

  /// No description provided for @knowledgeFilterEmpty.
  ///
  /// In en, this message translates to:
  /// **'No items in this filter'**
  String get knowledgeFilterEmpty;

  /// Knowledge strings slice 2: knowledgeOpenExternal
  ///
  /// In en, this message translates to:
  /// **'Open external link: {host}'**
  String knowledgeOpenExternal(String host);

  /// No description provided for @knowledgeView.
  ///
  /// In en, this message translates to:
  /// **'View'**
  String get knowledgeView;

  /// No description provided for @knowledgeRefresh.
  ///
  /// In en, this message translates to:
  /// **'Refresh'**
  String get knowledgeRefresh;

  /// Knowledge strings slice 3: knowledgeCachedError
  ///
  /// In en, this message translates to:
  /// **'Could not refresh: {reason} — showing saved copy from {time}'**
  String knowledgeCachedError(String reason, String time);

  /// No description provided for @knowledgeJustNow.
  ///
  /// In en, this message translates to:
  /// **'Just now'**
  String get knowledgeJustNow;

  /// Knowledge strings slice 3: knowledgeMinutesAgo
  ///
  /// In en, this message translates to:
  /// **'{count, plural, =0{0 minutes ago} =1{1 minute ago} zero{{count} minutes ago} one{1 minute ago} other{{count} minutes ago}}'**
  String knowledgeMinutesAgo(int count);

  /// Knowledge strings slice 3: knowledgeHoursAgo
  ///
  /// In en, this message translates to:
  /// **'{count, plural, =0{0 hours ago} =1{1 hour ago} zero{{count} hours ago} one{1 hour ago} other{{count} hours ago}}'**
  String knowledgeHoursAgo(int count);

  /// Knowledge strings slice 3: knowledgeDaysAgo
  ///
  /// In en, this message translates to:
  /// **'{count, plural, =0{0 days ago} =1{1 day ago} zero{{count} days ago} one{1 day ago} other{{count} days ago}}'**
  String knowledgeDaysAgo(int count);

  /// No description provided for @knowledgeSortBy.
  ///
  /// In en, this message translates to:
  /// **'Sort by'**
  String get knowledgeSortBy;

  /// No description provided for @knowledgeFileType.
  ///
  /// In en, this message translates to:
  /// **'File type'**
  String get knowledgeFileType;

  /// No description provided for @knowledgeAddedOn.
  ///
  /// In en, this message translates to:
  /// **'Added on'**
  String get knowledgeAddedOn;

  /// No description provided for @knowledgeUnavailableHere.
  ///
  /// In en, this message translates to:
  /// **'Not available here'**
  String get knowledgeUnavailableHere;

  /// No description provided for @knowledgePreviewUnavailable.
  ///
  /// In en, this message translates to:
  /// **'Preview could not load'**
  String get knowledgePreviewUnavailable;

  /// No description provided for @knowledgeProSection.
  ///
  /// In en, this message translates to:
  /// **'Pro'**
  String get knowledgeProSection;

  /// No description provided for @knowledgeIdLabel.
  ///
  /// In en, this message translates to:
  /// **'ID'**
  String get knowledgeIdLabel;

  /// No description provided for @knowledgeHashLabel.
  ///
  /// In en, this message translates to:
  /// **'SHA-256'**
  String get knowledgeHashLabel;

  /// No description provided for @knowledgeDetailNotFound.
  ///
  /// In en, this message translates to:
  /// **'This item no longer exists'**
  String get knowledgeDetailNotFound;

  /// No description provided for @knowledgeLoadMore.
  ///
  /// In en, this message translates to:
  /// **'Load more'**
  String get knowledgeLoadMore;

  /// Knowledge strings slice 3: knowledgeShowingCount
  ///
  /// In en, this message translates to:
  /// **'Showing {visible} of {total}'**
  String knowledgeShowingCount(int visible, int total);

  /// Knowledge strings slice 3: knowledgeStaleCache
  ///
  /// In en, this message translates to:
  /// **'Saved copy from {time} may be out of date'**
  String knowledgeStaleCache(String time);

  /// No description provided for @homeTitle.
  ///
  /// In en, this message translates to:
  /// **'Majlis — your team'**
  String get homeTitle;

  /// No description provided for @homeLeader.
  ///
  /// In en, this message translates to:
  /// **'The Leader'**
  String get homeLeader;

  /// No description provided for @homeLeaderRole.
  ///
  /// In en, this message translates to:
  /// **'Leads the team and reviews'**
  String get homeLeaderRole;

  /// No description provided for @homeWorkingNow.
  ///
  /// In en, this message translates to:
  /// **'Working now'**
  String get homeWorkingNow;

  /// No description provided for @homeLeaderTask.
  ///
  /// In en, this message translates to:
  /// **'Applying every style and resource to our work, turning stock into real value in Majlis.'**
  String get homeLeaderTask;

  /// No description provided for @homeProgressLabel.
  ///
  /// In en, this message translates to:
  /// **'Implementation task progress'**
  String get homeProgressLabel;

  /// Home strings: homeProgressGates
  ///
  /// In en, this message translates to:
  /// **'{percent}% — gates {passed}/{total}'**
  String homeProgressGates(int percent, int passed, int total);

  /// No description provided for @homeTeamMembers.
  ///
  /// In en, this message translates to:
  /// **'Team members'**
  String get homeTeamMembers;

  /// Home strings: homeTeamSummary
  ///
  /// In en, this message translates to:
  /// **'{count} agents — all with numbered tasks'**
  String homeTeamSummary(int count);

  /// No description provided for @homeNewTask.
  ///
  /// In en, this message translates to:
  /// **'New task'**
  String get homeNewTask;

  /// No description provided for @homeNavTeam.
  ///
  /// In en, this message translates to:
  /// **'Team'**
  String get homeNavTeam;

  /// No description provided for @routerProMode.
  ///
  /// In en, this message translates to:
  /// **'Pro mode'**
  String get routerProMode;

  /// No description provided for @routerProModeOnSubtitle.
  ///
  /// In en, this message translates to:
  /// **'The deep screens are open'**
  String get routerProModeOnSubtitle;

  /// No description provided for @routerProModeOffSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Simple surface only — turn it on for the deep screens'**
  String get routerProModeOffSubtitle;

  /// No description provided for @routerProTools.
  ///
  /// In en, this message translates to:
  /// **'Pro tools'**
  String get routerProTools;

  /// No description provided for @routerProToolsBody.
  ///
  /// In en, this message translates to:
  /// **'The depth screens arrive with their slices'**
  String get routerProToolsBody;

  /// No description provided for @routerNotFound.
  ///
  /// In en, this message translates to:
  /// **'This page doesn\'t exist'**
  String get routerNotFound;

  /// No description provided for @routerBackToTeam.
  ///
  /// In en, this message translates to:
  /// **'Back to the team'**
  String get routerBackToTeam;

  /// No description provided for @homeLeaderInitial.
  ///
  /// In en, this message translates to:
  /// **'L'**
  String get homeLeaderInitial;

  /// No description provided for @homeStateWorking.
  ///
  /// In en, this message translates to:
  /// **'Executing'**
  String get homeStateWorking;

  /// No description provided for @homeStateThinking.
  ///
  /// In en, this message translates to:
  /// **'Thinking'**
  String get homeStateThinking;

  /// No description provided for @homeStateWaiting.
  ///
  /// In en, this message translates to:
  /// **'Waiting'**
  String get homeStateWaiting;

  /// No description provided for @activityStubTitle.
  ///
  /// In en, this message translates to:
  /// **'Sample data'**
  String get activityStubTitle;

  /// No description provided for @activityStubDetail.
  ///
  /// In en, this message translates to:
  /// **'Stub data — not real activity.'**
  String get activityStubDetail;

  /// No description provided for @homeMemberTaskReview.
  ///
  /// In en, this message translates to:
  /// **'Reviewing Majlis slices before merge'**
  String get homeMemberTaskReview;

  /// No description provided for @homeMemberTaskGuide.
  ///
  /// In en, this message translates to:
  /// **'Preparing the app guide and tests'**
  String get homeMemberTaskGuide;

  /// No description provided for @homeMemberTaskAwaitingReview.
  ///
  /// In en, this message translates to:
  /// **'Waiting for non-executor review'**
  String get homeMemberTaskAwaitingReview;

  /// Knowledge size units slice: knowledgeSizeBytes
  ///
  /// In en, this message translates to:
  /// **'{value} B'**
  String knowledgeSizeBytes(String value);

  /// Knowledge size units slice: knowledgeSizeKilobytes
  ///
  /// In en, this message translates to:
  /// **'{value} KB'**
  String knowledgeSizeKilobytes(String value);

  /// Knowledge size units slice: knowledgeSizeMegabytes
  ///
  /// In en, this message translates to:
  /// **'{value} MB'**
  String knowledgeSizeMegabytes(String value);

  /// Home remaining strings: homeMemberName
  ///
  /// In en, this message translates to:
  /// **'Muse {number}'**
  String homeMemberName(int number);

  /// Home remaining strings: homeProgressPercent
  ///
  /// In en, this message translates to:
  /// **'{percent}%'**
  String homeProgressPercent(int percent);
}

class _AppLocalizationsDelegate
    extends LocalizationsDelegate<AppLocalizations> {
  const _AppLocalizationsDelegate();

  @override
  Future<AppLocalizations> load(Locale locale) {
    return SynchronousFuture<AppLocalizations>(lookupAppLocalizations(locale));
  }

  @override
  bool isSupported(Locale locale) => <String>[
    'ar',
    'de',
    'en',
    'es',
    'fa',
    'fr',
    'hi',
    'it',
    'ja',
    'pt',
    'ru',
    'tr',
    'ur',
    'zh',
  ].contains(locale.languageCode);

  @override
  bool shouldReload(_AppLocalizationsDelegate old) => false;
}

AppLocalizations lookupAppLocalizations(Locale locale) {
  // Lookup logic when only language code is specified.
  switch (locale.languageCode) {
    case 'ar':
      return AppLocalizationsAr();
    case 'de':
      return AppLocalizationsDe();
    case 'en':
      return AppLocalizationsEn();
    case 'es':
      return AppLocalizationsEs();
    case 'fa':
      return AppLocalizationsFa();
    case 'fr':
      return AppLocalizationsFr();
    case 'hi':
      return AppLocalizationsHi();
    case 'it':
      return AppLocalizationsIt();
    case 'ja':
      return AppLocalizationsJa();
    case 'pt':
      return AppLocalizationsPt();
    case 'ru':
      return AppLocalizationsRu();
    case 'tr':
      return AppLocalizationsTr();
    case 'ur':
      return AppLocalizationsUr();
    case 'zh':
      return AppLocalizationsZh();
  }

  throw FlutterError(
    'AppLocalizations.delegate failed to load unsupported locale "$locale". This is likely '
    'an issue with the localizations generation tool. Please file an issue '
    'on GitHub with a reproducible sample app and the gen-l10n configuration '
    'that was used.',
  );
}
