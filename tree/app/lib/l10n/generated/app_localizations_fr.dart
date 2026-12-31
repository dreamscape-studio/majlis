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
}
