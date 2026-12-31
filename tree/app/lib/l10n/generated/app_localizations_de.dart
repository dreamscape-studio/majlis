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

  @override
  String get activityOverviewSubtitle => 'Zusammenfassung der Teamaktivität';

  @override
  String get activityTimelineSubtitle => 'Alle Ereignisse in Reihenfolge';

  @override
  String get activityMentionsSubtitle => 'Wer dich erwähnt hat und wann';

  @override
  String get activityTasksSubtitle => 'Deine Aufgaben und ihr Status';

  @override
  String get activityApprovalsSubtitle => 'Anfragen, die deine Entscheidung brauchen';

  @override
  String get activityFilesSubtitle => 'Kürzlich geänderte Dateien';

  @override
  String get activityAgentsSubtitle => 'Status jedes Agenten';

  @override
  String get activityRunsSubtitle => 'Letzte Läufe und ihre Ergebnisse';

  @override
  String get activityMessagesSubtitle => 'Neueste Teamnachrichten';

  @override
  String get activityNotificationsSubtitle => 'Hinweise, die deine Aufmerksamkeit brauchen';

  @override
  String get activitySearchSubtitle => 'Gesamte Aktivität durchsuchen';

  @override
  String get activitySavedSubtitle => 'Gespeicherte Elemente zum Wiederfinden';

  @override
  String get activityHelpSubtitle => 'Jeder Bildschirm einfach erklärt';

  @override
  String get activityAccessibilitySubtitle => 'Zoom, Kontrast und Screenreader';

  @override
  String get activityDiagnosticsSubtitle => 'Detaillierter Systemzustand';

  @override
  String get activityAuditLogSubtitle => 'Wer hat was wann getan';

  @override
  String get activityRelayActivitySubtitle => 'Verbindungs- und Relay-Status';

  @override
  String get activityTokenUsageSubtitle => 'Nutzung pro Agent';

  @override
  String get activityMergeQueueSubtitle => 'Slices, die auf das Mergen warten';

  @override
  String get activityGatesSubtitle => 'Ergebnisse der Quality Gates';

  @override
  String get activityExportsSubtitle => 'Aktivität und Berichte exportieren';

  @override
  String get activityOverviewHelp => 'Zusammenfassung der Teamaktivität. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityTimelineHelp => 'Alle Ereignisse in Reihenfolge. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityMentionsHelp => 'Wer dich erwähnt hat und wann. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityTasksHelp => 'Deine Aufgaben und ihr Status. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityApprovalsHelp => 'Anfragen, die deine Entscheidung brauchen. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityFilesHelp => 'Kürzlich geänderte Dateien. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityAgentsHelp => 'Status jedes Agenten. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityRunsHelp => 'Letzte Läufe und ihre Ergebnisse. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityMessagesHelp => 'Neueste Teamnachrichten. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityNotificationsHelp => 'Hinweise, die deine Aufmerksamkeit brauchen. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activitySearchHelp => 'Gesamte Aktivität durchsuchen. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activitySavedHelp => 'Gespeicherte Elemente zum Wiederfinden. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityHelpHelp => 'Jeder Bildschirm einfach erklärt. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityAccessibilityHelp => 'Zoom, Kontrast und Screenreader. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityDiagnosticsHelp => 'Detaillierter Systemzustand. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityAuditLogHelp => 'Wer hat was wann getan. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityRelayActivityHelp => 'Verbindungs- und Relay-Status. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityTokenUsageHelp => 'Nutzung pro Agent. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityMergeQueueHelp => 'Slices, die auf das Mergen warten. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityGatesHelp => 'Ergebnisse der Quality Gates. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityExportsHelp => 'Aktivität und Berichte exportieren. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String activityScreenPosition(int index, int total) {
    return 'Bildschirm $index von $total';
  }

  @override
  String get activitySimpleModeSemantics => 'Einfacher Modus';

  @override
  String get activityProModeSemantics => 'Pro-Modus';

  @override
  String get knowledgeTitle => 'Wissen und Dateien';

  @override
  String get knowledgeSearchHint => 'Nach Name, Eigentümer oder Aufgabennummer suchen';

  @override
  String get knowledgeEmpty => 'Noch keine Dateien';

  @override
  String knowledgeNoResults(String query) {
    return 'Keine Ergebnisse für „$query“';
  }

  @override
  String get knowledgeClearSearch => 'Suche löschen';

  @override
  String get knowledgeLoading => 'Wissen wird geladen…';

  @override
  String knowledgeOffline(String time) {
    return 'Offline — letzte gespeicherte Kopie von $time';
  }

  @override
  String knowledgeUpdated(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Aktualisiert, $count Elemente',
      one: 'Aktualisiert, 1 Element',
      zero: 'Aktualisiert, 0 Elemente',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeReplaced => 'Ersetzt';

  @override
  String get knowledgeNew => 'Neu';

  @override
  String knowledgeUploading(int percent) {
    return 'Hochladen $percent %';
  }

  @override
  String get knowledgeUploadFailed => 'Hochladen fehlgeschlagen';

  @override
  String get knowledgeDownload => 'Herunterladen';

  @override
  String get knowledgeCopyName => 'Name kopieren';

  @override
  String get knowledgeCopyId => 'ID kopieren';

  @override
  String get knowledgeCopied => 'Kopiert';

  @override
  String get knowledgeNewerVersion => 'Diese Datei wurde durch eine neuere Version ersetzt';

  @override
  String get knowledgeReload => 'Neu laden';

  @override
  String knowledgeUsage(String used, String total) {
    return '$used von $total';
  }

  @override
  String get knowledgeFilterAll => 'Alle';

  @override
  String get knowledgeFilterMine => 'Meine Dateien';

  @override
  String get knowledgeFilterStatus => 'Statusdateien';

  @override
  String get knowledgeFilterDeliveries => 'Lieferungen';

  @override
  String get knowledgeFilterImages => 'Bilder';

  @override
  String get knowledgeFilterLinksNotes => 'Links & Notizen';

  @override
  String get knowledgeSortNewest => 'Zuletzt geändert';

  @override
  String get knowledgeSortName => 'Name A–Z';

  @override
  String get knowledgeSortLargest => 'Größte zuerst';

  @override
  String get knowledgeSortOldest => 'Älteste zuerst';

  @override
  String get knowledgeShowAll => 'Alle anzeigen';

  @override
  String get knowledgeUpdatesAvailable => 'Updates verfügbar';

  @override
  String get knowledgeNoPermission => 'Keine Berechtigung, dieses Element zu öffnen';

  @override
  String get knowledgeCancelUpload => 'Upload abbrechen';

  @override
  String get knowledgeRemoveLocal => 'Aus lokaler Liste entfernen';

  @override
  String get knowledgeTooLargeToPreview => 'Zu groß für Vorschau hier';

  @override
  String knowledgeSearchResultsCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count Ergebnisse',
      one: '1 Ergebnis',
      zero: '0 Ergebnisse',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeNoNew => 'Nichts Neues';

  @override
  String get knowledgeFilterEmpty => 'Keine Elemente in diesem Filter';

  @override
  String knowledgeOpenExternal(String host) {
    return 'Externen Link öffnen: $host';
  }

  @override
  String get knowledgeView => 'Ansehen';

  @override
  String get knowledgeRefresh => 'Aktualisieren';

  @override
  String knowledgeCachedError(String reason, String time) {
    return 'Aktualisierung fehlgeschlagen: $reason — gespeicherte Kopie von $time wird angezeigt';
  }

  @override
  String get knowledgeJustNow => 'Gerade eben';

  @override
  String knowledgeMinutesAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Vor $count Minuten',
      one: 'Vor 1 Minute',
      zero: 'Vor 0 Minuten',
    );
    return '$_temp0';
  }

  @override
  String knowledgeHoursAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Vor $count Stunden',
      one: 'Vor 1 Stunde',
      zero: 'Vor 0 Stunden',
    );
    return '$_temp0';
  }

  @override
  String knowledgeDaysAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Vor $count Tagen',
      one: 'Vor 1 Tag',
      zero: 'Vor 0 Tagen',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeSortBy => 'Sortieren nach';

  @override
  String get knowledgeFileType => 'Dateityp';

  @override
  String get knowledgeAddedOn => 'Hinzugefügt am';

  @override
  String get knowledgeUnavailableHere => 'Hier nicht verfügbar';

  @override
  String get knowledgePreviewUnavailable => 'Vorschau konnte nicht geladen werden';

  @override
  String get knowledgeProSection => 'Pro';

  @override
  String get knowledgeIdLabel => 'ID';

  @override
  String get knowledgeHashLabel => 'SHA-256';

  @override
  String get knowledgeDetailNotFound => 'Dieses Element existiert nicht mehr';

  @override
  String get knowledgeLoadMore => 'Mehr laden';

  @override
  String knowledgeShowingCount(int visible, int total) {
    return '$visible von $total werden angezeigt';
  }

  @override
  String knowledgeStaleCache(String time) {
    return 'Gespeicherte Kopie von $time ist möglicherweise veraltet';
  }

  @override
  String get homeTitle => 'Majlis — dein Team';

  @override
  String get homeLeader => 'Der Leiter';

  @override
  String get homeLeaderRole => 'Führt das Team und prüft';

  @override
  String get homeWorkingNow => 'Arbeitet gerade';

  @override
  String get homeLeaderTask => 'Wendet jeden Stil und jede Ressource auf unsere Arbeit an und verwandelt Bestand in echten Wert in Majlis.';

  @override
  String get homeProgressLabel => 'Fortschritt der Umsetzungsaufgabe';

  @override
  String homeProgressGates(int percent, int passed, int total) {
    return '$percent % — Prüfungen $passed/$total';
  }

  @override
  String get homeTeamMembers => 'Teammitglieder';

  @override
  String homeTeamSummary(int count) {
    return '$count Agenten — alle mit nummerierten Aufgaben';
  }

  @override
  String get homeNewTask => 'Neue Aufgabe';

  @override
  String get homeNavTeam => 'Team';

  @override
  String get routerProMode => 'Pro-Modus';

  @override
  String get routerProModeOnSubtitle => 'Die tiefen Bildschirme sind offen';

  @override
  String get routerProModeOffSubtitle => 'Nur die einfache Oberfläche — für die tiefen Bildschirme einschalten';

  @override
  String get routerProTools => 'Pro-Werkzeuge';

  @override
  String get routerProToolsBody => 'Die Tiefen-Bildschirme kommen mit ihren Scheiben';

  @override
  String get routerNotFound => 'Diese Seite existiert nicht';

  @override
  String get routerBackToTeam => 'Zurück zum Team';

  @override
  String get homeLeaderInitial => 'L';

  @override
  String get homeStateWorking => 'Führt aus';

  @override
  String get homeStateThinking => 'Denkt nach';

  @override
  String get homeStateWaiting => 'Wartend';

  @override
  String get activityStubTitle => 'Beispieldaten';

  @override
  String get activityStubDetail => 'Platzhalterdaten — keine echte Aktivität.';

  @override
  String get homeMemberTaskReview => 'Majlis-Slices vor dem Merge prüfen';

  @override
  String get homeMemberTaskGuide => 'App-Anleitung und Tests vorbereiten';

  @override
  String get homeMemberTaskAwaitingReview => 'Wartet auf Prüfung durch Nicht-Ausführenden';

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
    return '$percent %';
  }

}
