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

  @override
  String get knowledgeFilterMine => 'I miei file';

  @override
  String get knowledgeFilterStatus => 'File di stato';

  @override
  String get knowledgeFilterDeliveries => 'Consegne';

  @override
  String get knowledgeFilterImages => 'Immagini';

  @override
  String get knowledgeFilterLinksNotes => 'Link e note';

  @override
  String get knowledgeSortNewest => 'Modificati di recente';

  @override
  String get knowledgeSortName => 'Nome A–Z';

  @override
  String get knowledgeSortLargest => 'Più grandi prima';

  @override
  String get knowledgeSortOldest => 'Più vecchi prima';

  @override
  String get knowledgeShowAll => 'Mostra tutto';

  @override
  String get knowledgeUpdatesAvailable => 'Aggiornamenti disponibili';

  @override
  String get knowledgeNoPermission => 'Nessun permesso per aprire questo elemento';

  @override
  String get knowledgeCancelUpload => 'Annulla caricamento';

  @override
  String get knowledgeRemoveLocal => 'Rimuovi dall\'elenco locale';

  @override
  String get knowledgeTooLargeToPreview => 'Troppo grande per l\'anteprima qui';

  @override
  String knowledgeSearchResultsCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count risultati',
      many: '$count risultati',
      one: '1 risultato',
      zero: '0 risultati',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeNoNew => 'Niente di nuovo';

  @override
  String get knowledgeFilterEmpty => 'Nessun elemento in questo filtro';

  @override
  String knowledgeOpenExternal(String host) {
    return 'Apri link esterno: $host';
  }

  @override
  String get knowledgeView => 'Visualizza';

  @override
  String get knowledgeRefresh => 'Aggiorna';

  @override
  String knowledgeCachedError(String reason, String time) {
    return 'Aggiornamento non riuscito: $reason — viene mostrata la copia salvata di $time';
  }

  @override
  String get knowledgeJustNow => 'Proprio ora';

  @override
  String knowledgeMinutesAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count minuti fa',
      one: '1 minuto fa',
      zero: '0 minuti fa',
      many: '$count minuti fa',
    );
    return '$_temp0';
  }

  @override
  String knowledgeHoursAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count ore fa',
      one: '1 ora fa',
      zero: '0 ore fa',
      many: '$count ore fa',
    );
    return '$_temp0';
  }

  @override
  String knowledgeDaysAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count giorni fa',
      one: '1 giorno fa',
      zero: '0 giorni fa',
      many: '$count giorni fa',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeSortBy => 'Ordina per';

  @override
  String get knowledgeFileType => 'Tipo di file';

  @override
  String get knowledgeAddedOn => 'Aggiunto il';

  @override
  String get knowledgeUnavailableHere => 'Non disponibile qui';

  @override
  String get knowledgePreviewUnavailable => 'Impossibile caricare l\'anteprima';

  @override
  String get knowledgeProSection => 'Pro';

  @override
  String get knowledgeIdLabel => 'ID';

  @override
  String get knowledgeHashLabel => 'SHA-256';

  @override
  String get knowledgeDetailNotFound => 'Questo elemento non esiste più';

  @override
  String get knowledgeLoadMore => 'Carica altro';

  @override
  String knowledgeShowingCount(int visible, int total) {
    return 'Visualizzazione di $visible di $total';
  }

  @override
  String knowledgeStaleCache(String time) {
    return 'La copia salvata di $time potrebbe non essere aggiornata';
  }

  @override
  String get homeTitle => 'Majlis — il tuo team';

  @override
  String get homeLeader => 'Il leader';

  @override
  String get homeLeaderRole => 'Guida il team e revisiona';

  @override
  String get homeWorkingNow => 'Al lavoro ora';

  @override
  String get homeLeaderTask => 'Applica ogni stile e risorsa al nostro lavoro e trasforma l\'inventario in valore reale in Majlis.';

  @override
  String get homeProgressLabel => 'Avanzamento dell\'attività di implementazione';

  @override
  String homeProgressGates(int percent, int passed, int total) {
    return '$percent% — controlli $passed/$total';
  }

  @override
  String get homeTeamMembers => 'Membri del team';

  @override
  String homeTeamSummary(int count) {
    return '$count agenti — tutti con attività numerate';
  }

  @override
  String get homeNewTask => 'Nuova attività';

  @override
  String get homeNavTeam => 'Team';

  @override
  String get routerProMode => 'Modalità Pro';

  @override
  String get routerProModeOnSubtitle => 'Le schermate profonde sono aperte';

  @override
  String get routerProModeOffSubtitle => 'Solo la superficie semplice: attivala per le schermate profonde';

  @override
  String get routerProTools => 'Strumenti Pro';

  @override
  String get routerProToolsBody => 'Le schermate di profondità arrivano con le loro fette';

  @override
  String get routerNotFound => 'Questa pagina non esiste';

  @override
  String get routerBackToTeam => 'Torna al team';

  @override
  String get homeLeaderInitial => 'L';

  @override
  String get homeStateWorking => 'Esegue';

  @override
  String get homeStateThinking => 'Sta pensando';

  @override
  String get homeStateWaiting => 'In attesa';

  @override
  String get activityStubTitle => 'Dati di esempio';

  @override
  String get activityStubDetail => 'Dati segnaposto — non è attività reale.';

  @override
  String get homeMemberTaskReview => 'Revisione delle parti Majlis prima della fusione';

  @override
  String get homeMemberTaskGuide => 'Preparazione della guida dell\'app e dei test';

  @override
  String get homeMemberTaskAwaitingReview => 'In attesa di revisione da non esecutore';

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

}
