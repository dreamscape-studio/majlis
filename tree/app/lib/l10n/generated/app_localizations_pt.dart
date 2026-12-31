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

  @override
  String get activityOverviewSubtitle => 'Resumo da atividade da equipa';

  @override
  String get activityTimelineSubtitle => 'Todos os eventos por ordem';

  @override
  String get activityMentionsSubtitle => 'Quem o mencionou e quando';

  @override
  String get activityTasksSubtitle => 'As suas tarefas e o respetivo estado';

  @override
  String get activityApprovalsSubtitle => 'Pedidos que precisam da sua decisão';

  @override
  String get activityFilesSubtitle => 'Ficheiros alterados recentemente';

  @override
  String get activityAgentsSubtitle => 'Estado de cada agente';

  @override
  String get activityRunsSubtitle => 'Execuções recentes e os respetivos resultados';

  @override
  String get activityMessagesSubtitle => 'Mensagens recentes da equipa';

  @override
  String get activityNotificationsSubtitle => 'Alertas que precisam da sua atenção';

  @override
  String get activitySearchSubtitle => 'Pesquisar em toda a atividade';

  @override
  String get activitySavedSubtitle => 'Itens guardados para rever';

  @override
  String get activityHelpSubtitle => 'Cada ecrã explicado em linguagem simples';

  @override
  String get activityAccessibilitySubtitle => 'Zoom, contraste e leitor de ecrã';

  @override
  String get activityDiagnosticsSubtitle => 'Saúde detalhada do sistema';

  @override
  String get activityAuditLogSubtitle => 'Quem fez o quê e quando';

  @override
  String get activityRelayActivitySubtitle => 'Estado da ligação e do relay';

  @override
  String get activityTokenUsageSubtitle => 'Utilização de cada agente';

  @override
  String get activityMergeQueueSubtitle => 'Fatias à espera de fusão';

  @override
  String get activityGatesSubtitle => 'Resultados das portas de qualidade';

  @override
  String get activityExportsSubtitle => 'Exportar atividade e relatórios';

  @override
  String get activityOverviewHelp => 'Resumo da atividade da equipa. Abra-o a partir do menu Atividade.';

  @override
  String get activityTimelineHelp => 'Todos os eventos por ordem. Abra-o a partir do menu Atividade.';

  @override
  String get activityMentionsHelp => 'Quem o mencionou e quando. Abra-o a partir do menu Atividade.';

  @override
  String get activityTasksHelp => 'As suas tarefas e o respetivo estado. Abra-o a partir do menu Atividade.';

  @override
  String get activityApprovalsHelp => 'Pedidos que precisam da sua decisão. Abra-o a partir do menu Atividade.';

  @override
  String get activityFilesHelp => 'Ficheiros alterados recentemente. Abra-o a partir do menu Atividade.';

  @override
  String get activityAgentsHelp => 'Estado de cada agente. Abra-o a partir do menu Atividade.';

  @override
  String get activityRunsHelp => 'Execuções recentes e os respetivos resultados. Abra-o a partir do menu Atividade.';

  @override
  String get activityMessagesHelp => 'Mensagens recentes da equipa. Abra-o a partir do menu Atividade.';

  @override
  String get activityNotificationsHelp => 'Alertas que precisam da sua atenção. Abra-o a partir do menu Atividade.';

  @override
  String get activitySearchHelp => 'Pesquisar em toda a atividade. Abra-o a partir do menu Atividade.';

  @override
  String get activitySavedHelp => 'Itens guardados para rever. Abra-o a partir do menu Atividade.';

  @override
  String get activityHelpHelp => 'Cada ecrã explicado em linguagem simples. Abra-o a partir do menu Atividade.';

  @override
  String get activityAccessibilityHelp => 'Zoom, contraste e leitor de ecrã. Abra-o a partir do menu Atividade.';

  @override
  String get activityDiagnosticsHelp => 'Saúde detalhada do sistema. Abra-o a partir do menu Atividade.';

  @override
  String get activityAuditLogHelp => 'Quem fez o quê e quando. Abra-o a partir do menu Atividade.';

  @override
  String get activityRelayActivityHelp => 'Estado da ligação e do relay. Abra-o a partir do menu Atividade.';

  @override
  String get activityTokenUsageHelp => 'Utilização de cada agente. Abra-o a partir do menu Atividade.';

  @override
  String get activityMergeQueueHelp => 'Fatias à espera de fusão. Abra-o a partir do menu Atividade.';

  @override
  String get activityGatesHelp => 'Resultados das portas de qualidade. Abra-o a partir do menu Atividade.';

  @override
  String get activityExportsHelp => 'Exportar atividade e relatórios. Abra-o a partir do menu Atividade.';

  @override
  String activityScreenPosition(int index, int total) {
    return 'Ecrã $index de $total';
  }

  @override
  String get activitySimpleModeSemantics => 'Modo simples';

  @override
  String get activityProModeSemantics => 'Modo pro';

  @override
  String get knowledgeTitle => 'Conhecimento e ficheiros';

  @override
  String get knowledgeSearchHint => 'Pesquisar por nome, proprietário ou número da tarefa';

  @override
  String get knowledgeEmpty => 'Ainda não há ficheiros';

  @override
  String knowledgeNoResults(String query) {
    return 'Sem resultados para «$query»';
  }

  @override
  String get knowledgeClearSearch => 'Limpar pesquisa';

  @override
  String get knowledgeLoading => 'A carregar conhecimento…';

  @override
  String knowledgeOffline(String time) {
    return 'Offline — última cópia guardada de $time';
  }

  @override
  String knowledgeUpdated(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Atualizado, $count itens',
      many: 'Atualizado, $count itens',
      one: 'Atualizado, 1 item',
      zero: 'Atualizado, 0 itens',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeReplaced => 'Substituído';

  @override
  String get knowledgeNew => 'Novo';

  @override
  String knowledgeUploading(int percent) {
    return 'A enviar $percent%';
  }

  @override
  String get knowledgeUploadFailed => 'Falha no envio';

  @override
  String get knowledgeDownload => 'Transferir';

  @override
  String get knowledgeCopyName => 'Copiar nome';

  @override
  String get knowledgeCopyId => 'Copiar ID';

  @override
  String get knowledgeCopied => 'Copiado';

  @override
  String get knowledgeNewerVersion => 'Este ficheiro foi substituído por uma versão mais recente';

  @override
  String get knowledgeReload => 'Recarregar';

  @override
  String knowledgeUsage(String used, String total) {
    return '$used de $total';
  }

  @override
  String get knowledgeFilterAll => 'Todos';
}
