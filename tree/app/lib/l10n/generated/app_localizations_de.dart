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
  String get knowledge => 'Wissen';

  @override
  String get settings => 'Einstellungen';

  @override
  String get cancel => 'Abbrechen';

  @override
  String get retry => 'Erneut versuchen';

  @override
  String get simpleMode => 'Einfach';

  @override
  String get proMode => 'Pro';

  @override
  String get statusOnline => 'Online';

  @override
  String get statusBusy => 'Beschäftigt';

  @override
  String get waiting => 'Wartend';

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
  String get chatRefreshFailed =>
      'Aktualisieren fehlgeschlagen. Bitte erneut versuchen.';

  @override
  String get chatSendFailed => 'Senden fehlgeschlagen';

  @override
  String get chatMessageTooLarge =>
      'Nachricht zu groß zum Senden. Kürze sie und versuche es erneut.';

  @override
  String get identityLoadFailed =>
      'Die Identität dieses Geräts konnte nicht geladen werden. Bitte erneut versuchen.';

  @override
  String get chatStorageLoadFailed =>
      'Die gespeicherten Chatdaten dieses Geräts konnten nicht geladen werden. Versuchen Sie es erneut.';

  @override
  String get chatFailedToOpen =>
      'Nachrichten, die nicht geöffnet werden konnten';

  @override
  String get chatProEnvelope => 'Versiegelter Umschlag';

  @override
  String chatDeadLetterCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count Nachrichten konnten nicht gesendet werden',
      one: '1 Nachricht konnte nicht gesendet werden',
      zero: 'Keine fehlgeschlagenen Nachrichten',
    );
    return '$_temp0';
  }

  @override
  String get chatDeadLetterRetryFailed => 'Senden weiterhin fehlgeschlagen';

  @override
  String get chatDeadLetterPermanent =>
      'Diese Nachricht kann so nicht gesendet werden. Erneutes Versuchen hilft nicht; du kannst sie verwerfen.';

  @override
  String get chatDeadLetterAbandon => 'Verwerfen';

  @override
  String get chatDeadLetterAbandonBody =>
      'Diese Nachricht endgültig verwerfen? Sie wird nicht gesendet.';

  @override
  String get chatDeadLetterAbandonFailed =>
      'Verwerfen fehlgeschlagen. Bitte erneut versuchen.';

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
  String get activityApprovalsSubtitle =>
      'Anfragen, die deine Entscheidung brauchen';

  @override
  String get activityFilesSubtitle => 'Kürzlich geänderte Dateien';

  @override
  String get activityAgentsSubtitle => 'Status jedes Agenten';

  @override
  String get activityRunsSubtitle => 'Letzte Läufe und ihre Ergebnisse';

  @override
  String get activityMessagesSubtitle => 'Neueste Teamnachrichten';

  @override
  String get activityNotificationsSubtitle =>
      'Hinweise, die deine Aufmerksamkeit brauchen';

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
  String get activityOverviewHelp =>
      'Zusammenfassung der Teamaktivität. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityTimelineHelp =>
      'Alle Ereignisse in Reihenfolge. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityMentionsHelp =>
      'Wer dich erwähnt hat und wann. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityTasksHelp =>
      'Deine Aufgaben und ihr Status. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityApprovalsHelp =>
      'Anfragen, die deine Entscheidung brauchen. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityFilesHelp =>
      'Kürzlich geänderte Dateien. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityAgentsHelp =>
      'Status jedes Agenten. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityRunsHelp =>
      'Letzte Läufe und ihre Ergebnisse. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityMessagesHelp =>
      'Neueste Teamnachrichten. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityNotificationsHelp =>
      'Hinweise, die deine Aufmerksamkeit brauchen. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activitySearchHelp =>
      'Gesamte Aktivität durchsuchen. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activitySavedHelp =>
      'Gespeicherte Elemente zum Wiederfinden. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityHelpHelp =>
      'Jeder Bildschirm einfach erklärt. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityAccessibilityHelp =>
      'Zoom, Kontrast und Screenreader. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityDiagnosticsHelp =>
      'Detaillierter Systemzustand. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityAuditLogHelp =>
      'Wer hat was wann getan. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityRelayActivityHelp =>
      'Verbindungs- und Relay-Status. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityTokenUsageHelp =>
      'Nutzung pro Agent. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityMergeQueueHelp =>
      'Slices, die auf das Mergen warten. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityGatesHelp =>
      'Ergebnisse der Quality Gates. Öffnen Sie sie über das Menü „Aktivität“.';

  @override
  String get activityExportsHelp =>
      'Aktivität und Berichte exportieren. Öffnen Sie sie über das Menü „Aktivität“.';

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
  String get knowledgeSearchHint =>
      'Nach Name, Eigentümer oder Aufgabennummer suchen';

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
  String get knowledgeNewerVersion =>
      'Diese Datei wurde durch eine neuere Version ersetzt';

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
  String get knowledgeNoPermission =>
      'Keine Berechtigung, dieses Element zu öffnen';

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
  String get knowledgePreviewUnavailable =>
      'Vorschau konnte nicht geladen werden';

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
  String get homeLeaderTask =>
      'Wendet jeden Stil und jede Ressource auf unsere Arbeit an und verwandelt Bestand in echten Wert in Majlis.';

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
  String get routerProModeOffSubtitle =>
      'Nur die einfache Oberfläche — für die tiefen Bildschirme einschalten';

  @override
  String get routerProTools => 'Pro-Werkzeuge';

  @override
  String get routerProToolsBody =>
      'Die Tiefen-Bildschirme kommen mit ihren Scheiben';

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
  String get homeMemberTaskAwaitingReview =>
      'Wartet auf Prüfung durch Nicht-Ausführenden';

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

  @override
  String get decisionInboxTitle => 'Entscheidungen';

  @override
  String get decisionInboxEmptyTitle => 'Alles erledigt';

  @override
  String get decisionInboxEmptyDetail => 'Nichts wartet auf dich.';

  @override
  String get decisionInboxApprove => 'Genehmigen';

  @override
  String get decisionInboxReject => 'Ablehnen';

  @override
  String get decisionInboxUrgencyLow => 'Niedrig';

  @override
  String get decisionInboxUrgencyNormal => 'Normal';

  @override
  String get decisionInboxUrgencyHigh => 'Hoch';

  @override
  String decisionInboxPendingCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count Entscheidungen warten',
      one: '1 Entscheidung wartet',
      zero: '0 Entscheidungen warten',
    );
    return '$_temp0';
  }

  @override
  String get relayConfigTitle => 'Relay-Einstellungen';

  @override
  String get relayEndpoint => 'Relay-Endpunkt (https)';

  @override
  String get relayEnqueueToken => 'Enqueue-Token';

  @override
  String get relayPollToken => 'Poll-Token';

  @override
  String get relayAckToken => 'Ack-Token';

  @override
  String get relaySave => 'Relay speichern';

  @override
  String get relayClear => 'Relay löschen';

  @override
  String get relayClearConfirmBody =>
      'Gespeicherten Relay-Endpunkt und Tokens von diesem Gerät entfernen? Sie müssen sie erneut eingeben, um ein Relay zu nutzen.';

  @override
  String get relaySaved =>
      'Relay gespeichert. Es wird beim Neustart der App verwendet.';

  @override
  String get relayCleared =>
      'Relay gelöscht. Beim Neustart der App wird der lokale Loopback verwendet.';

  @override
  String get relayInvalid =>
      'Prüfe Endpunkt und Tokens: Ein https-Endpunkt und alle drei Tokens sind erforderlich.';

  @override
  String get relayLoadFailed =>
      'Die Relay-Einstellungen konnten auf diesem Gerät nicht gelesen oder gespeichert werden.';

  @override
  String get relayRestartNote =>
      'Nur im sicheren Speicher dieses Geräts abgelegt. Änderungen gelten ab dem Neustart der App.';

  @override
  String get chatRelayNotice =>
      'Dein Relay-Chat: Nachrichten werden auf diesem Gerät versiegelt und über dein konfiguriertes Relay gesendet';

  @override
  String get peerPairingTitle => 'Peer-Kopplung';

  @override
  String get peerYourCode => 'Dein Kopplungscode (sicher zu teilen)';

  @override
  String get peerYourFingerprint => 'Dein Fingerabdruck';

  @override
  String get peerCodeLabel => 'Kopplungscode des Peers';

  @override
  String get peerSave => 'Peer koppeln';

  @override
  String get peerClear => 'Kopplung entfernen';

  @override
  String get peerClearConfirmBody =>
      'Gespeicherte Kopplung von diesem Gerät entfernen? Sie benötigen den Kopplungscode des Gegenübers erneut, um sich zu koppeln.';

  @override
  String get peerSaved =>
      'Peer gekoppelt. Beim Neustart der App wird der Peer-Chat verwendet, wenn dein Relay konfiguriert ist.';

  @override
  String get peerCleared =>
      'Kopplung entfernt. Der Selbst-Chat wird beim Neustart der App verwendet.';

  @override
  String get peerInvalid =>
      'Prüfe den Kopplungscode: Es muss der vollständige Code vom Gerät des Peers sein, nicht deiner.';

  @override
  String get peerLoadFailed =>
      'Die Kopplung konnte auf diesem Gerät nicht gelesen oder gespeichert werden.';

  @override
  String get peerRestartNote =>
      'Nur im sicheren Speicher dieses Geräts abgelegt. Änderungen gelten ab dem Neustart der App, und der Peer-Chat braucht auch dein konfiguriertes Relay. Vergleiche die Fingerabdrücke mit deinem Peer über einen vertrauenswürdigen Kanal. Beide Geräte müssen dasselbe Relay verwenden.';

  @override
  String get peerPairedFingerprint => 'Fingerabdruck des gekoppelten Peers';

  @override
  String get chatPeerNotice =>
      'Peer-Chat: Nachrichten werden auf diesem Gerät für deinen gekoppelten Peer versiegelt und über dein konfiguriertes Relay gesendet';
}
