// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for German (`de`).
class AppLocalizationsDe extends AppLocalizations {
  AppLocalizationsDe([String locale = 'de']) : super(locale);

  @override
  String get appName => 'Majlis';

  @override
  String get home => 'Start';

  @override
  String get agents => 'Agenten';

  @override
  String get tasks => 'Aufgaben';

  @override
  String get knowledge => 'Wissen';

  @override
  String get settings => 'Einstellungen';

  @override
  String get ambassador => 'Botschafter';

  @override
  String get addAgent => 'Agent hinzufügen';

  @override
  String get search => 'Suchen';

  @override
  String get save => 'Speichern';

  @override
  String get cancel => 'Abbrechen';

  @override
  String get delete => 'Löschen';

  @override
  String get edit => 'Bearbeiten';

  @override
  String get done => 'Fertig';

  @override
  String get back => 'Zurück';

  @override
  String get next => 'Weiter';

  @override
  String get loading => 'Wird geladen…';

  @override
  String get errorGeneric => 'Etwas ist schiefgelaufen';

  @override
  String get emptyState => 'Hier ist noch nichts';

  @override
  String get retry => 'Erneut versuchen';

  @override
  String get signIn => 'Anmelden';

  @override
  String get signOut => 'Abmelden';

  @override
  String get profile => 'Profil';

  @override
  String get notifications => 'Benachrichtigungen';

  @override
  String get language => 'Sprache';

  @override
  String get theme => 'Design';

  @override
  String get simpleMode => 'Einfach';

  @override
  String get proMode => 'Pro';

  @override
  String get statusOnline => 'Online';

  @override
  String get statusOffline => 'Offline';

  @override
  String get statusBusy => 'Beschäftigt';

  @override
  String get waiting => 'Wartend';

  @override
  String get connected => 'Verbunden';

  @override
  String get disconnected => 'Getrennt';

  @override
  String get confirm => 'Bestätigen';

  @override
  String get close => 'Schließen';

  @override
  String get help => 'Hilfe';

  @override
  String get about => 'Info';

  @override
  String version(String version) {
    return 'Version $version';
  }

  @override
  String welcomeUser(String name) {
    return 'Willkommen, $name';
  }

  @override
  String taskCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count Aufgaben',
      one: '1 Aufgabe',
      zero: 'Keine Aufgaben',
    );
    return '$_temp0';
  }

  @override
  String get chatTitle => 'Chat';

  @override
  String get chatMessages => 'Nachrichten';

  @override
  String get chatLoopbackNotice =>
      'Lokaler Loopback-Chat: Nachrichten werden auf diesem Gerät über das lokale Relay versiegelt und geöffnet';

  @override
  String get chatEmpty => 'Noch keine Nachrichten — schreiben Sie die erste';

  @override
  String get chatComposeHint => 'Nachricht schreiben…';

  @override
  String get chatSend => 'Senden';

  @override
  String get chatRefresh => 'Aktualisieren';

  @override
  String get chatSendFailed => 'Senden fehlgeschlagen';

  @override
  String get chatFailedToOpen =>
      'Nachrichten, die nicht geöffnet werden konnten';

  @override
  String get chatProEnvelope => 'Versiegelter Umschlag';

  @override
  String get activityTitle => 'Aktivität';

  @override
  String get activityEmpty => 'Hier ist noch keine Aktivität';

  @override
  String activityError(String error) {
    return 'Ein Fehler ist aufgetreten: $error';
  }

  @override
  String get activityOverviewTitle => 'Übersicht';

  @override
  String get activityTimelineTitle => 'Zeitverlauf';

  @override
  String get activityMentionsTitle => 'Erwähnungen';

  @override
  String get activityTasksTitle => 'Aufgaben';

  @override
  String get activityApprovalsTitle => 'Genehmigungen';

  @override
  String get activityFilesTitle => 'Dateien';

  @override
  String get activityAgentsTitle => 'Agenten';

  @override
  String get activityRunsTitle => 'Läufe';

  @override
  String get activityMessagesTitle => 'Nachrichten';

  @override
  String get activityNotificationsTitle => 'Benachrichtigungen';

  @override
  String get activitySearchTitle => 'Aktivität suchen';

  @override
  String get activitySavedTitle => 'Gespeichert';

  @override
  String get activityHelpTitle => 'Hilfe';

  @override
  String get activityAccessibilityTitle => 'Barrierefreiheit';

  @override
  String get activityDiagnosticsTitle => 'Diagnose';

  @override
  String get activityAuditLogTitle => 'Prüfprotokoll';

  @override
  String get activityRelayActivityTitle => 'Relay-Aktivität';

  @override
  String get activityTokenUsageTitle => 'Tokenverbrauch';

  @override
  String get activityMergeQueueTitle => 'Merge-Warteschlange';

  @override
  String get activityGatesTitle => 'Qualitätstore';

  @override
  String get activityExportsTitle => 'Exporte';
}
