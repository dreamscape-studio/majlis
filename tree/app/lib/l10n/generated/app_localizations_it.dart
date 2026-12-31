// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for Italian (`it`).
class AppLocalizationsIt extends AppLocalizations {
  AppLocalizationsIt([String locale = 'it']) : super(locale);

  @override
  String get appName => 'Majlis';

  @override
  String get home => 'Home';

  @override
  String get agents => 'Agenti';

  @override
  String get tasks => 'Attività';

  @override
  String get knowledge => 'Conoscenza';

  @override
  String get settings => 'Impostazioni';

  @override
  String get ambassador => 'Ambasciatore';

  @override
  String get addAgent => 'Aggiungi agente';

  @override
  String get search => 'Cerca';

  @override
  String get save => 'Salva';

  @override
  String get cancel => 'Annulla';

  @override
  String get delete => 'Elimina';

  @override
  String get edit => 'Modifica';

  @override
  String get done => 'Fatto';

  @override
  String get back => 'Indietro';

  @override
  String get next => 'Avanti';

  @override
  String get loading => 'Caricamento…';

  @override
  String get errorGeneric => 'Si è verificato un errore';

  @override
  String get emptyState => 'Ancora niente qui';

  @override
  String get retry => 'Riprova';

  @override
  String get signIn => 'Accedi';

  @override
  String get signOut => 'Esci';

  @override
  String get profile => 'Profilo';

  @override
  String get notifications => 'Notifiche';

  @override
  String get language => 'Lingua';

  @override
  String get theme => 'Tema';

  @override
  String get simpleMode => 'Semplice';

  @override
  String get proMode => 'Pro';

  @override
  String get statusOnline => 'Online';

  @override
  String get statusOffline => 'Offline';

  @override
  String get statusBusy => 'Occupato';

  @override
  String get waiting => 'In attesa';

  @override
  String get connected => 'Connesso';

  @override
  String get disconnected => 'Disconnesso';

  @override
  String get confirm => 'Conferma';

  @override
  String get close => 'Chiudi';

  @override
  String get help => 'Aiuto';

  @override
  String get about => 'Informazioni';

  @override
  String version(String version) {
    return 'Versione $version';
  }

  @override
  String welcomeUser(String name) {
    return 'Ciao, $name';
  }

  @override
  String taskCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count attività',
      many: '$count attività',
      one: '1 attività',
      zero: 'Nessuna attività',
    );
    return '$_temp0';
  }

  @override
  String get chatTitle => 'Chat';

  @override
  String get chatMessages => 'Messaggi';

  @override
  String get chatLoopbackNotice =>
      'Chat locale in loopback: i messaggi vengono sigillati e aperti su questo dispositivo tramite il relay locale';

  @override
  String get chatEmpty => 'Nessun messaggio: scrivi il primo';

  @override
  String get chatComposeHint => 'Scrivi un messaggio…';

  @override
  String get chatSend => 'Invia';

  @override
  String get chatRefresh => 'Aggiorna';

  @override
  String get chatSendFailed => 'Invio non riuscito';

  @override
  String get chatFailedToOpen => 'Messaggi che non è stato possibile aprire';

  @override
  String get chatProEnvelope => 'Busta sigillata';

  @override
  String get activityTitle => 'Attività';

  @override
  String get activityEmpty => 'Nessuna attività qui per ora';

  @override
  String activityError(String error) {
    return 'Si è verificato un errore: $error';
  }

  @override
  String get activityOverviewTitle => 'Panoramica';

  @override
  String get activityTimelineTitle => 'Cronologia';

  @override
  String get activityMentionsTitle => 'Menzioni';

  @override
  String get activityTasksTitle => 'Attività';

  @override
  String get activityApprovalsTitle => 'Approvazioni';

  @override
  String get activityFilesTitle => 'File';

  @override
  String get activityAgentsTitle => 'Agenti';

  @override
  String get activityRunsTitle => 'Esecuzioni';

  @override
  String get activityMessagesTitle => 'Messaggi';

  @override
  String get activityNotificationsTitle => 'Notifiche';

  @override
  String get activitySearchTitle => 'Cerca attività';

  @override
  String get activitySavedTitle => 'Salvati';

  @override
  String get activityHelpTitle => 'Aiuto';

  @override
  String get activityAccessibilityTitle => 'Accessibilità';

  @override
  String get activityDiagnosticsTitle => 'Diagnostica';

  @override
  String get activityAuditLogTitle => 'Registro di audit';

  @override
  String get activityRelayActivityTitle => 'Attività del relay';

  @override
  String get activityTokenUsageTitle => 'Utilizzo dei token';

  @override
  String get activityMergeQueueTitle => 'Coda di merge';

  @override
  String get activityGatesTitle => 'Controlli di qualità';

  @override
  String get activityExportsTitle => 'Esportazioni';

  @override
  String get activityOverviewSubtitle => 'Riepilogo dell\'attività del team';

  @override
  String get activityTimelineSubtitle => 'Tutti gli eventi in ordine';

  @override
  String get activityMentionsSubtitle => 'Chi ti ha menzionato e quando';

  @override
  String get activityTasksSubtitle => 'Le tue attività e il loro stato';

  @override
  String get activityApprovalsSubtitle => 'Richieste che richiedono la tua decisione';

  @override
  String get activityFilesSubtitle => 'File modificati di recente';

  @override
  String get activityAgentsSubtitle => 'Stato di ogni agente';

  @override
  String get activityRunsSubtitle => 'Esecuzioni recenti e i loro risultati';

  @override
  String get activityMessagesSubtitle => 'Ultimi messaggi del team';

  @override
  String get activityNotificationsSubtitle => 'Avvisi che richiedono la tua attenzione';

  @override
  String get activitySearchSubtitle => 'Cerca in tutta l\'attività';

  @override
  String get activitySavedSubtitle => 'Elementi salvati da rivedere';

  @override
  String get activityHelpSubtitle => 'Ogni schermata spiegata in linguaggio semplice';

  @override
  String get activityAccessibilitySubtitle => 'Zoom, contrasto e lettore di schermo';

  @override
  String get activityDiagnosticsSubtitle => 'Salute dettagliata del sistema';

  @override
  String get activityAuditLogSubtitle => 'Chi ha fatto cosa e quando';

  @override
  String get activityRelayActivitySubtitle => 'Stato della connessione e del relay';

  @override
  String get activityTokenUsageSubtitle => 'Utilizzo di ogni agente';

  @override
  String get activityMergeQueueSubtitle => 'Slice in attesa di merge';

  @override
  String get activityGatesSubtitle => 'Risultati dei gate di qualità';

  @override
  String get activityExportsSubtitle => 'Esporta attività e report';

  @override
  String get activityOverviewHelp => 'Riepilogo dell\'attività del team. Aprila dal menu Attività.';

  @override
  String get activityTimelineHelp => 'Tutti gli eventi in ordine. Aprila dal menu Attività.';

  @override
  String get activityMentionsHelp => 'Chi ti ha menzionato e quando. Aprila dal menu Attività.';

  @override
  String get activityTasksHelp => 'Le tue attività e il loro stato. Aprila dal menu Attività.';

  @override
  String get activityApprovalsHelp => 'Richieste che richiedono la tua decisione. Aprila dal menu Attività.';

  @override
  String get activityFilesHelp => 'File modificati di recente. Aprila dal menu Attività.';

  @override
  String get activityAgentsHelp => 'Stato di ogni agente. Aprila dal menu Attività.';

  @override
  String get activityRunsHelp => 'Esecuzioni recenti e i loro risultati. Aprila dal menu Attività.';

  @override
  String get activityMessagesHelp => 'Ultimi messaggi del team. Aprila dal menu Attività.';

  @override
  String get activityNotificationsHelp => 'Avvisi che richiedono la tua attenzione. Aprila dal menu Attività.';

  @override
  String get activitySearchHelp => 'Cerca in tutta l\'attività. Aprila dal menu Attività.';

  @override
  String get activitySavedHelp => 'Elementi salvati da rivedere. Aprila dal menu Attività.';

  @override
  String get activityHelpHelp => 'Ogni schermata spiegata in linguaggio semplice. Aprila dal menu Attività.';

  @override
  String get activityAccessibilityHelp => 'Zoom, contrasto e lettore di schermo. Aprila dal menu Attività.';

  @override
  String get activityDiagnosticsHelp => 'Salute dettagliata del sistema. Aprila dal menu Attività.';

  @override
  String get activityAuditLogHelp => 'Chi ha fatto cosa e quando. Aprila dal menu Attività.';

  @override
  String get activityRelayActivityHelp => 'Stato della connessione e del relay. Aprila dal menu Attività.';

  @override
  String get activityTokenUsageHelp => 'Utilizzo di ogni agente. Aprila dal menu Attività.';

  @override
  String get activityMergeQueueHelp => 'Slice in attesa di merge. Aprila dal menu Attività.';

  @override
  String get activityGatesHelp => 'Risultati dei gate di qualità. Aprila dal menu Attività.';

  @override
  String get activityExportsHelp => 'Esporta attività e report. Aprila dal menu Attività.';

  @override
  String activityScreenPosition(int index, int total) {
    return 'Schermata $index di $total';
  }

  @override
  String get activitySimpleModeSemantics => 'Modalità semplice';

  @override
  String get activityProModeSemantics => 'Modalità pro';

  @override
  String get knowledgeTitle => 'Conoscenza e file';

  @override
  String get knowledgeSearchHint => 'Cerca per nome, proprietario o numero di attività';

  @override
  String get knowledgeEmpty => 'Nessun file ancora';

  @override
  String knowledgeNoResults(String query) {
    return 'Nessun risultato per «$query»';
  }

  @override
  String get knowledgeClearSearch => 'Cancella ricerca';

  @override
  String get knowledgeLoading => 'Caricamento conoscenza…';

  @override
  String knowledgeOffline(String time) {
    return 'Offline — ultima copia salvata: $time';
  }

  @override
  String knowledgeUpdated(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Aggiornato, $count elementi',
      many: 'Aggiornato, $count elementi',
      one: 'Aggiornato, 1 elemento',
      zero: 'Aggiornato, 0 elementi',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeReplaced => 'Sostituito';

  @override
  String get knowledgeNew => 'Nuovo';

  @override
  String knowledgeUploading(int percent) {
    return 'Invio $percent%';
  }

  @override
  String get knowledgeUploadFailed => 'Invio non riuscito';

  @override
  String get knowledgeDownload => 'Scarica';

  @override
  String get knowledgeCopyName => 'Copia nome';

  @override
  String get knowledgeCopyId => 'Copia ID';

  @override
  String get knowledgeCopied => 'Copiato';

  @override
  String get knowledgeNewerVersion => 'Questo file è stato sostituito da una versione più recente';

  @override
  String get knowledgeReload => 'Ricarica';

  @override
  String knowledgeUsage(String used, String total) {
    return '$used di $total';
  }

  @override
  String get knowledgeFilterAll => 'Tutti';
}
