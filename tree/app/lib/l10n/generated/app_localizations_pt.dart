// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for Portuguese (`pt`).
class AppLocalizationsPt extends AppLocalizations {
  AppLocalizationsPt([String locale = 'pt']) : super(locale);

  @override
  String get appName => 'Majlis';

  @override
  String get home => 'Início';

  @override
  String get agents => 'Agentes';

  @override
  String get tasks => 'Tarefas';

  @override
  String get knowledge => 'Conhecimento';

  @override
  String get settings => 'Definições';

  @override
  String get ambassador => 'Embaixador';

  @override
  String get addAgent => 'Adicionar agente';

  @override
  String get search => 'Pesquisar';

  @override
  String get save => 'Guardar';

  @override
  String get cancel => 'Cancelar';

  @override
  String get delete => 'Eliminar';

  @override
  String get edit => 'Editar';

  @override
  String get done => 'Concluído';

  @override
  String get back => 'Voltar';

  @override
  String get next => 'Seguinte';

  @override
  String get loading => 'A carregar…';

  @override
  String get errorGeneric => 'Algo correu mal';

  @override
  String get emptyState => 'Ainda não há nada aqui';

  @override
  String get retry => 'Tentar novamente';

  @override
  String get signIn => 'Iniciar sessão';

  @override
  String get signOut => 'Terminar sessão';

  @override
  String get profile => 'Perfil';

  @override
  String get notifications => 'Notificações';

  @override
  String get language => 'Idioma';

  @override
  String get theme => 'Tema';

  @override
  String get simpleMode => 'Simples';

  @override
  String get proMode => 'Pro';

  @override
  String get statusOnline => 'Online';

  @override
  String get statusOffline => 'Offline';

  @override
  String get statusBusy => 'Ocupado';

  @override
  String get waiting => 'À espera';

  @override
  String get connected => 'Conectado';

  @override
  String get disconnected => 'Desconectado';

  @override
  String get confirm => 'Confirmar';

  @override
  String get close => 'Fechar';

  @override
  String get help => 'Ajuda';

  @override
  String get about => 'Acerca de';

  @override
  String version(String version) {
    return 'Versão $version';
  }

  @override
  String welcomeUser(String name) {
    return 'Boas-vindas, $name';
  }

  @override
  String taskCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count tarefas',
      many: '$count tarefas',
      one: '1 tarefa',
      zero: 'Sem tarefas',
    );
    return '$_temp0';
  }

  @override
  String get chatTitle => 'Conversa';

  @override
  String get chatMessages => 'Mensagens';

  @override
  String get chatLoopbackNotice =>
      'Conversa local em loopback: as mensagens são seladas e abertas neste dispositivo pelo relé local';

  @override
  String get chatEmpty => 'Ainda sem mensagens — escreva a primeira';

  @override
  String get chatComposeHint => 'Escreva uma mensagem…';

  @override
  String get chatSend => 'Enviar';

  @override
  String get chatRefresh => 'Atualizar';

  @override
  String get chatSendFailed => 'Não foi possível enviar';

  @override
  String get chatFailedToOpen => 'Mensagens que não puderam ser abertas';

  @override
  String get chatProEnvelope => 'Envelope selado';

  @override
  String get activityTitle => 'Atividade';

  @override
  String get activityEmpty => 'Ainda não há atividade aqui';

  @override
  String activityError(String error) {
    return 'Ocorreu um erro: $error';
  }

  @override
  String get activityOverviewTitle => 'Visão geral';

  @override
  String get activityTimelineTitle => 'Cronologia';

  @override
  String get activityMentionsTitle => 'Menções';

  @override
  String get activityTasksTitle => 'Tarefas';

  @override
  String get activityApprovalsTitle => 'Aprovações';

  @override
  String get activityFilesTitle => 'Ficheiros';

  @override
  String get activityAgentsTitle => 'Agentes';

  @override
  String get activityRunsTitle => 'Execuções';

  @override
  String get activityMessagesTitle => 'Mensagens';

  @override
  String get activityNotificationsTitle => 'Notificações';

  @override
  String get activitySearchTitle => 'Pesquisar atividade';

  @override
  String get activitySavedTitle => 'Guardados';

  @override
  String get activityHelpTitle => 'Ajuda';

  @override
  String get activityAccessibilityTitle => 'Acessibilidade';

  @override
  String get activityDiagnosticsTitle => 'Diagnósticos';

  @override
  String get activityAuditLogTitle => 'Registo de auditoria';

  @override
  String get activityRelayActivityTitle => 'Atividade do relé';

  @override
  String get activityTokenUsageTitle => 'Uso de tokens';

  @override
  String get activityMergeQueueTitle => 'Fila de merge';

  @override
  String get activityGatesTitle => 'Controlos de qualidade';

  @override
  String get activityExportsTitle => 'Exportações';
}
