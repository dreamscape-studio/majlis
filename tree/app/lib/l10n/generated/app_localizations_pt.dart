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

  @override
  String get knowledgeFilterMine => 'Os meus ficheiros';

  @override
  String get knowledgeFilterStatus => 'Ficheiros de estado';

  @override
  String get knowledgeFilterDeliveries => 'Entregas';

  @override
  String get knowledgeFilterImages => 'Imagens';

  @override
  String get knowledgeFilterLinksNotes => 'Ligações e notas';

  @override
  String get knowledgeSortNewest => 'Alterados recentemente';

  @override
  String get knowledgeSortName => 'Nome A–Z';

  @override
  String get knowledgeSortLargest => 'Maiores primeiro';

  @override
  String get knowledgeSortOldest => 'Mais antigos primeiro';

  @override
  String get knowledgeShowAll => 'Mostrar tudo';

  @override
  String get knowledgeUpdatesAvailable => 'Atualizações disponíveis';

  @override
  String get knowledgeNoPermission => 'Sem permissão para abrir este item';

  @override
  String get knowledgeCancelUpload => 'Cancelar envio';

  @override
  String get knowledgeRemoveLocal => 'Remover da lista local';

  @override
  String get knowledgeTooLargeToPreview => 'Demasiado grande para pré-visualizar aqui';

  @override
  String knowledgeSearchResultsCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count resultados',
      many: '$count resultados',
      one: '1 resultado',
      zero: '0 resultados',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeNoNew => 'Nada de novo';

  @override
  String get knowledgeFilterEmpty => 'Sem itens neste filtro';

  @override
  String knowledgeOpenExternal(String host) {
    return 'Abrir ligação externa: $host';
  }

  @override
  String get knowledgeView => 'Ver';

  @override
  String get knowledgeRefresh => 'Atualizar';

  @override
  String knowledgeCachedError(String reason, String time) {
    return 'Não foi possível atualizar: $reason — a mostrar a cópia guardada de $time';
  }

  @override
  String get knowledgeJustNow => 'Agora mesmo';

  @override
  String knowledgeMinutesAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Há $count minutos',
      one: 'Há 1 minuto',
      zero: 'Há 0 minutos',
      many: 'Há $count minutos',
    );
    return '$_temp0';
  }

  @override
  String knowledgeHoursAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Há $count horas',
      one: 'Há 1 hora',
      zero: 'Há 0 horas',
      many: 'Há $count horas',
    );
    return '$_temp0';
  }

  @override
  String knowledgeDaysAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Há $count dias',
      one: 'Há 1 dia',
      zero: 'Há 0 dias',
      many: 'Há $count dias',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeSortBy => 'Ordenar por';

  @override
  String get knowledgeFileType => 'Tipo de ficheiro';

  @override
  String get knowledgeAddedOn => 'Adicionado em';

  @override
  String get knowledgeUnavailableHere => 'Não disponível aqui';

  @override
  String get knowledgePreviewUnavailable => 'Não foi possível carregar a pré-visualização';

  @override
  String get knowledgeProSection => 'Pro';

  @override
  String get knowledgeIdLabel => 'ID';

  @override
  String get knowledgeHashLabel => 'SHA-256';

  @override
  String get knowledgeDetailNotFound => 'Este item já não existe';

  @override
  String get knowledgeLoadMore => 'Carregar mais';

  @override
  String knowledgeShowingCount(int visible, int total) {
    return 'A mostrar $visible de $total';
  }

  @override
  String knowledgeStaleCache(String time) {
    return 'A cópia guardada de $time pode estar desatualizada';
  }

  @override
  String get homeTitle => 'Majlis — a tua equipa';

  @override
  String get homeLeader => 'O líder';

  @override
  String get homeLeaderRole => 'Lidera a equipa e revê';

  @override
  String get homeWorkingNow => 'A trabalhar agora';

  @override
  String get homeLeaderTask => 'Aplica cada estilo e recurso ao nosso trabalho e transforma o inventário em valor real no Majlis.';

  @override
  String get homeProgressLabel => 'Progresso da tarefa de implementação';

  @override
  String homeProgressGates(int percent, int passed, int total) {
    return '$percent% — verificações $passed/$total';
  }

  @override
  String get homeTeamMembers => 'Membros da equipa';

  @override
  String homeTeamSummary(int count) {
    return '$count agentes — todos com tarefas numeradas';
  }

  @override
  String get homeNewTask => 'Nova tarefa';

  @override
  String get homeNavTeam => 'Equipa';

  @override
  String get routerProMode => 'Modo Pro';

  @override
  String get routerProModeOnSubtitle => 'Os ecrãs profundos estão abertos';

  @override
  String get routerProModeOffSubtitle => 'Apenas a superfície simples — ative-a para os ecrãs profundos';

  @override
  String get routerProTools => 'Ferramentas Pro';

  @override
  String get routerProToolsBody => 'Os ecrãs de profundidade chegam com as suas fatias';

  @override
  String get routerNotFound => 'Esta página não existe';

  @override
  String get routerBackToTeam => 'Voltar à equipa';

  @override
  String get homeLeaderInitial => 'L';

  @override
  String get homeStateWorking => 'A executar';

  @override
  String get homeStateThinking => 'A pensar';

  @override
  String get homeStateWaiting => 'À espera';

  @override
  String get activityStubTitle => 'Dados de exemplo';

  @override
  String get activityStubDetail => 'Dados fictícios — não é atividade real.';

  @override
  String get homeMemberTaskReview => 'A rever fatias do Majlis antes da fusão';

  @override
  String get homeMemberTaskGuide => 'A preparar o guia da app e os testes';

  @override
  String get homeMemberTaskAwaitingReview => 'À espera de revisão de não executor';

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
