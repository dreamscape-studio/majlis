// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for French (`fr`).
class AppLocalizationsFr extends AppLocalizations {
  AppLocalizationsFr([String locale = 'fr']) : super(locale);

  @override
  String get appName => 'Majlis';

  @override
  String get home => 'Accueil';

  @override
  String get agents => 'Agents';

  @override
  String get tasks => 'Tâches';

  @override
  String get knowledge => 'Connaissances';

  @override
  String get settings => 'Paramètres';

  @override
  String get ambassador => 'Ambassadeur';

  @override
  String get addAgent => 'Ajouter un agent';

  @override
  String get search => 'Rechercher';

  @override
  String get save => 'Enregistrer';

  @override
  String get cancel => 'Annuler';

  @override
  String get delete => 'Supprimer';

  @override
  String get edit => 'Modifier';

  @override
  String get done => 'Terminé';

  @override
  String get back => 'Retour';

  @override
  String get next => 'Suivant';

  @override
  String get loading => 'Chargement…';

  @override
  String get errorGeneric => 'Une erreur s\'est produite';

  @override
  String get emptyState => 'Rien ici pour le moment';

  @override
  String get retry => 'Réessayer';

  @override
  String get signIn => 'Se connecter';

  @override
  String get signOut => 'Se déconnecter';

  @override
  String get profile => 'Profil';

  @override
  String get notifications => 'Notifications';

  @override
  String get language => 'Langue';

  @override
  String get theme => 'Thème';

  @override
  String get simpleMode => 'Simple';

  @override
  String get proMode => 'Pro';

  @override
  String get statusOnline => 'En ligne';

  @override
  String get statusOffline => 'Hors ligne';

  @override
  String get statusBusy => 'Occupé';

  @override
  String get waiting => 'En attente';

  @override
  String get connected => 'Connecté';

  @override
  String get disconnected => 'Déconnecté';

  @override
  String get confirm => 'Confirmer';

  @override
  String get close => 'Fermer';

  @override
  String get help => 'Aide';

  @override
  String get about => 'À propos';

  @override
  String version(String version) {
    return 'Version $version';
  }

  @override
  String welcomeUser(String name) {
    return 'Bienvenue, $name';
  }

  @override
  String taskCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count tâches',
      many: '$count tâches',
      one: '1 tâche',
      zero: 'Aucune tâche',
    );
    return '$_temp0';
  }

  @override
  String get chatTitle => 'Discussion';

  @override
  String get chatMessages => 'Messages';

  @override
  String get chatLoopbackNotice =>
      'Discussion locale en boucle : les messages sont scellés et ouverts sur cet appareil via le relais local';

  @override
  String get chatEmpty => 'Aucun message — écrivez le premier';

  @override
  String get chatComposeHint => 'Écrire un message…';

  @override
  String get chatSend => 'Envoyer';

  @override
  String get chatRefresh => 'Actualiser';

  @override
  String get chatSendFailed => 'Échec de l\'envoi';

  @override
  String get chatFailedToOpen => 'Messages impossibles à ouvrir';

  @override
  String get chatProEnvelope => 'Enveloppe scellée';

  @override
  String get activityTitle => 'Activité';

  @override
  String get activityEmpty => 'Aucune activité ici pour le moment';

  @override
  String activityError(String error) {
    return 'Une erreur s\'est produite : $error';
  }

  @override
  String get activityOverviewTitle => 'Vue d\'ensemble';

  @override
  String get activityTimelineTitle => 'Chronologie';

  @override
  String get activityMentionsTitle => 'Mentions';

  @override
  String get activityTasksTitle => 'Tâches';

  @override
  String get activityApprovalsTitle => 'Approbations';

  @override
  String get activityFilesTitle => 'Fichiers';

  @override
  String get activityAgentsTitle => 'Agents';

  @override
  String get activityRunsTitle => 'Exécutions';

  @override
  String get activityMessagesTitle => 'Messages';

  @override
  String get activityNotificationsTitle => 'Notifications';

  @override
  String get activitySearchTitle => 'Recherche d\'activité';

  @override
  String get activitySavedTitle => 'Enregistrés';

  @override
  String get activityHelpTitle => 'Aide';

  @override
  String get activityAccessibilityTitle => 'Accessibilité';

  @override
  String get activityDiagnosticsTitle => 'Diagnostics';

  @override
  String get activityAuditLogTitle => 'Journal d\'audit';

  @override
  String get activityRelayActivityTitle => 'Activité du relais';

  @override
  String get activityTokenUsageTitle => 'Utilisation des jetons';

  @override
  String get activityMergeQueueTitle => 'File de fusion';

  @override
  String get activityGatesTitle => 'Contrôles qualité';

  @override
  String get activityExportsTitle => 'Exportations';

  @override
  String get activityOverviewSubtitle => 'Résumé de l\'activité de l\'équipe';

  @override
  String get activityTimelineSubtitle => 'Tous les événements dans l\'ordre';

  @override
  String get activityMentionsSubtitle => 'Qui vous a mentionné et quand';

  @override
  String get activityTasksSubtitle => 'Vos tâches et leur état';

  @override
  String get activityApprovalsSubtitle => 'Demandes en attente de votre décision';

  @override
  String get activityFilesSubtitle => 'Fichiers modifiés récemment';

  @override
  String get activityAgentsSubtitle => 'État de chaque agent';

  @override
  String get activityRunsSubtitle => 'Exécutions récentes et leurs résultats';

  @override
  String get activityMessagesSubtitle => 'Derniers messages de l\'équipe';

  @override
  String get activityNotificationsSubtitle => 'Alertes nécessitant votre attention';

  @override
  String get activitySearchSubtitle => 'Rechercher dans toute l\'activité';

  @override
  String get activitySavedSubtitle => 'Éléments enregistrés pour y revenir';

  @override
  String get activityHelpSubtitle => 'Chaque écran expliqué simplement';

  @override
  String get activityAccessibilitySubtitle => 'Zoom, contraste et lecteur d\'écran';

  @override
  String get activityDiagnosticsSubtitle => 'État détaillé du système';

  @override
  String get activityAuditLogSubtitle => 'Qui a fait quoi et quand';

  @override
  String get activityRelayActivitySubtitle => 'État de la connexion et du relais';

  @override
  String get activityTokenUsageSubtitle => 'Utilisation par agent';

  @override
  String get activityMergeQueueSubtitle => 'Tranches en attente de fusion';

  @override
  String get activityGatesSubtitle => 'Résultats des contrôles qualité';

  @override
  String get activityExportsSubtitle => 'Exporter l\'activité et les rapports';

  @override
  String get activityOverviewHelp => 'Résumé de l\'activité de l\'équipe. Ouvrez-le depuis le menu Activité.';

  @override
  String get activityTimelineHelp => 'Tous les événements dans l\'ordre. Ouvrez-le depuis le menu Activité.';

  @override
  String get activityMentionsHelp => 'Qui vous a mentionné et quand. Ouvrez-le depuis le menu Activité.';

  @override
  String get activityTasksHelp => 'Vos tâches et leur état. Ouvrez-le depuis le menu Activité.';

  @override
  String get activityApprovalsHelp => 'Demandes en attente de votre décision. Ouvrez-le depuis le menu Activité.';

  @override
  String get activityFilesHelp => 'Fichiers modifiés récemment. Ouvrez-le depuis le menu Activité.';

  @override
  String get activityAgentsHelp => 'État de chaque agent. Ouvrez-le depuis le menu Activité.';

  @override
  String get activityRunsHelp => 'Exécutions récentes et leurs résultats. Ouvrez-le depuis le menu Activité.';

  @override
  String get activityMessagesHelp => 'Derniers messages de l\'équipe. Ouvrez-le depuis le menu Activité.';

  @override
  String get activityNotificationsHelp => 'Alertes nécessitant votre attention. Ouvrez-le depuis le menu Activité.';

  @override
  String get activitySearchHelp => 'Rechercher dans toute l\'activité. Ouvrez-le depuis le menu Activité.';

  @override
  String get activitySavedHelp => 'Éléments enregistrés pour y revenir. Ouvrez-le depuis le menu Activité.';

  @override
  String get activityHelpHelp => 'Chaque écran expliqué simplement. Ouvrez-le depuis le menu Activité.';

  @override
  String get activityAccessibilityHelp => 'Zoom, contraste et lecteur d\'écran. Ouvrez-le depuis le menu Activité.';

  @override
  String get activityDiagnosticsHelp => 'État détaillé du système. Ouvrez-le depuis le menu Activité.';

  @override
  String get activityAuditLogHelp => 'Qui a fait quoi et quand. Ouvrez-le depuis le menu Activité.';

  @override
  String get activityRelayActivityHelp => 'État de la connexion et du relais. Ouvrez-le depuis le menu Activité.';

  @override
  String get activityTokenUsageHelp => 'Utilisation par agent. Ouvrez-le depuis le menu Activité.';

  @override
  String get activityMergeQueueHelp => 'Tranches en attente de fusion. Ouvrez-le depuis le menu Activité.';

  @override
  String get activityGatesHelp => 'Résultats des contrôles qualité. Ouvrez-le depuis le menu Activité.';

  @override
  String get activityExportsHelp => 'Exporter l\'activité et les rapports. Ouvrez-le depuis le menu Activité.';

  @override
  String activityScreenPosition(int index, int total) {
    return 'Écran $index sur $total';
  }

  @override
  String get activitySimpleModeSemantics => 'Mode simple';

  @override
  String get activityProModeSemantics => 'Mode pro';

  @override
  String get knowledgeTitle => 'Connaissances et fichiers';

  @override
  String get knowledgeSearchHint => 'Rechercher par nom, propriétaire ou numéro de tâche';

  @override
  String get knowledgeEmpty => 'Aucun fichier pour le moment';

  @override
  String knowledgeNoResults(String query) {
    return 'Aucun résultat pour « $query »';
  }

  @override
  String get knowledgeClearSearch => 'Effacer la recherche';

  @override
  String get knowledgeLoading => 'Chargement des connaissances…';

  @override
  String knowledgeOffline(String time) {
    return 'Hors ligne — dernière copie enregistrée de $time';
  }

  @override
  String knowledgeUpdated(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Mis à jour, $count éléments',
      many: 'Mis à jour, $count éléments',
      one: 'Mis à jour, 1 élément',
      zero: 'Mis à jour, 0 élément',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeReplaced => 'Remplacé';

  @override
  String get knowledgeNew => 'Nouveau';

  @override
  String knowledgeUploading(int percent) {
    return 'Envoi $percent %';
  }

  @override
  String get knowledgeUploadFailed => 'Échec de l\'envoi';

  @override
  String get knowledgeDownload => 'Télécharger';

  @override
  String get knowledgeCopyName => 'Copier le nom';

  @override
  String get knowledgeCopyId => 'Copier l\'ID';

  @override
  String get knowledgeCopied => 'Copié';

  @override
  String get knowledgeNewerVersion => 'Ce fichier a été remplacé par une version plus récente';

  @override
  String get knowledgeReload => 'Recharger';

  @override
  String knowledgeUsage(String used, String total) {
    return '$used sur $total';
  }

  @override
  String get knowledgeFilterAll => 'Tous';

  @override
  String get knowledgeFilterMine => 'Mes fichiers';

  @override
  String get knowledgeFilterStatus => 'Fichiers de statut';

  @override
  String get knowledgeFilterDeliveries => 'Livraisons';

  @override
  String get knowledgeFilterImages => 'Images';

  @override
  String get knowledgeFilterLinksNotes => 'Liens et notes';

  @override
  String get knowledgeSortNewest => 'Récemment modifiés';

  @override
  String get knowledgeSortName => 'Nom A–Z';

  @override
  String get knowledgeSortLargest => 'Plus grands d\'abord';

  @override
  String get knowledgeSortOldest => 'Plus anciens d\'abord';

  @override
  String get knowledgeShowAll => 'Tout afficher';

  @override
  String get knowledgeUpdatesAvailable => 'Mises à jour disponibles';

  @override
  String get knowledgeNoPermission => 'Aucune autorisation d\'ouvrir cet élément';

  @override
  String get knowledgeCancelUpload => 'Annuler l\'envoi';

  @override
  String get knowledgeRemoveLocal => 'Retirer de la liste locale';

  @override
  String get knowledgeTooLargeToPreview => 'Trop volumineux pour l\'aperçu ici';

  @override
  String knowledgeSearchResultsCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count résultats',
      many: '$count résultats',
      one: '1 résultat',
      zero: '0 résultat',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeNoNew => 'Rien de nouveau';

  @override
  String get knowledgeFilterEmpty => 'Aucun élément dans ce filtre';

  @override
  String knowledgeOpenExternal(String host) {
    return 'Ouvrir le lien externe : $host';
  }

  @override
  String get knowledgeView => 'Voir';

  @override
  String get knowledgeRefresh => 'Actualiser';

  @override
  String knowledgeCachedError(String reason, String time) {
    return 'Actualisation impossible : $reason — affichage de la copie enregistrée de $time';
  }

  @override
  String get knowledgeJustNow => 'À l\'instant';

  @override
  String knowledgeMinutesAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Il y a $count minutes',
      one: 'Il y a 1 minute',
      zero: 'Il y a 0 minutes',
      many: 'Il y a $count minutes',
    );
    return '$_temp0';
  }

  @override
  String knowledgeHoursAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Il y a $count heures',
      one: 'Il y a 1 heure',
      zero: 'Il y a 0 heures',
      many: 'Il y a $count heures',
    );
    return '$_temp0';
  }

  @override
  String knowledgeDaysAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Il y a $count jours',
      one: 'Il y a 1 jour',
      zero: 'Il y a 0 jours',
      many: 'Il y a $count jours',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeSortBy => 'Trier par';

  @override
  String get knowledgeFileType => 'Type de fichier';

  @override
  String get knowledgeAddedOn => 'Ajouté le';

  @override
  String get knowledgeUnavailableHere => 'Non disponible ici';

  @override
  String get knowledgePreviewUnavailable => 'L\'aperçu n\'a pas pu se charger';

  @override
  String get knowledgeProSection => 'Pro';

  @override
  String get knowledgeIdLabel => 'ID';

  @override
  String get knowledgeHashLabel => 'SHA-256';

  @override
  String get knowledgeDetailNotFound => 'Cet élément n\'existe plus';

  @override
  String get knowledgeLoadMore => 'Charger plus';

  @override
  String knowledgeShowingCount(int visible, int total) {
    return 'Affichage de $visible sur $total';
  }

  @override
  String knowledgeStaleCache(String time) {
    return 'La copie enregistrée de $time est peut-être obsolète';
  }

  @override
  String get homeTitle => 'Majlis — votre équipe';

  @override
  String get homeLeader => 'Le leader';

  @override
  String get homeLeaderRole => 'Dirige l\'équipe et relit';

  @override
  String get homeWorkingNow => 'Au travail';

  @override
  String get homeLeaderTask => 'Applique chaque style et chaque ressource à notre travail et transforme le stock en valeur réelle dans Majlis.';

  @override
  String get homeProgressLabel => 'Avancement de la tâche de mise en œuvre';

  @override
  String homeProgressGates(int percent, int passed, int total) {
    return '$percent % — contrôles $passed/$total';
  }

  @override
  String get homeTeamMembers => 'Membres de l\'équipe';

  @override
  String homeTeamSummary(int count) {
    return '$count agents — tous avec des tâches numérotées';
  }

  @override
  String get homeNewTask => 'Nouvelle tâche';

  @override
  String get homeNavTeam => 'Équipe';

  @override
  String get routerProMode => 'Mode Pro';

  @override
  String get routerProModeOnSubtitle => 'Les écrans profonds sont ouverts';

  @override
  String get routerProModeOffSubtitle => 'Surface simple uniquement — activez-la pour les écrans profonds';

  @override
  String get routerProTools => 'Outils Pro';

  @override
  String get routerProToolsBody => 'Les écrans de profondeur arrivent avec leurs tranches';

  @override
  String get routerNotFound => 'Cette page n\'existe pas';

  @override
  String get routerBackToTeam => 'Retour à l\'équipe';

  @override
  String get homeLeaderInitial => 'L';

  @override
  String get homeStateWorking => 'Exécution';

  @override
  String get homeStateThinking => 'Réflexion';

  @override
  String get homeStateWaiting => 'En attente';

  @override
  String get activityStubTitle => 'Données d\'exemple';

  @override
  String get activityStubDetail => 'Données fictives — pas une activité réelle.';

  @override
  String get homeMemberTaskReview => 'Relecture des tranches Majlis avant fusion';

  @override
  String get homeMemberTaskGuide => 'Préparation du guide de l\'app et des tests';

  @override
  String get homeMemberTaskAwaitingReview => 'En attente de relecture par un non-exécutant';

  @override
  String knowledgeSizeBytes(String value) {
    return '$value o';
  }

  @override
  String knowledgeSizeKilobytes(String value) {
    return '$value Ko';
  }

  @override
  String knowledgeSizeMegabytes(String value) {
    return '$value Mo';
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
