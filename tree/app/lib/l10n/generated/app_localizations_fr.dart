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
}
