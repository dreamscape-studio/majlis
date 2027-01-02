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
  String get knowledge => 'Conhecimento';

  @override
  String get settings => 'Definições';

  @override
  String get cancel => 'Cancelar';

  @override
  String get retry => 'Tentar novamente';

  @override
  String get simpleMode => 'Simples';

  @override
  String get proMode => 'Pro';

  @override
  String get statusOnline => 'Online';

  @override
  String get statusBusy => 'Ocupado';

  @override
  String get waiting => 'À espera';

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
  String get chatRefreshFailed =>
      'Não foi possível atualizar. Tente novamente.';

  @override
  String get chatSendFailed => 'Não foi possível enviar';

  @override
  String get chatMessageTooLarge =>
      'Mensagem demasiado grande para enviar. Encurte-a e tente novamente.';

  @override
  String get identityLoadFailed =>
      'Não foi possível carregar a identidade deste dispositivo. Tente novamente.';

  @override
  String get chatStorageLoadFailed =>
      'Não foi possível carregar os dados de conversa guardados deste dispositivo. Tente novamente.';

  @override
  String get chatFailedToOpen => 'Mensagens que não puderam ser abertas';

  @override
  String get chatProEnvelope => 'Envelope selado';

  @override
  String chatDeadLetterCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count mensagens não puderam ser enviadas',
      many: '$count mensagens não puderam ser enviadas',
      one: '1 mensagem não pôde ser enviada',
      zero: 'Nenhuma mensagem não pôde ser enviada',
    );
    return '$_temp0';
  }

  @override
  String get chatDeadLetterRetryFailed => 'Ainda não foi possível enviar';

  @override
  String get chatDeadLetterPermanent =>
      'Esta mensagem não pode ser enviada como está. Tentar novamente não ajudará; você pode descartá-la.';

  @override
  String get chatDeadLetterAbandon => 'Descartar';

  @override
  String get chatDeadLetterAbandonBody =>
      'Descartar esta mensagem para sempre? Ela não será enviada.';

  @override
  String get chatDeadLetterAbandonFailed =>
      'Não foi possível descartar. Tente novamente.';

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
  String get activityRunsSubtitle =>
      'Execuções recentes e os respetivos resultados';

  @override
  String get activityMessagesSubtitle => 'Mensagens recentes da equipa';

  @override
  String get activityNotificationsSubtitle =>
      'Alertas que precisam da sua atenção';

  @override
  String get activitySearchSubtitle => 'Pesquisar em toda a atividade';

  @override
  String get activitySavedSubtitle => 'Itens guardados para rever';

  @override
  String get activityHelpSubtitle => 'Cada ecrã explicado em linguagem simples';

  @override
  String get activityAccessibilitySubtitle =>
      'Zoom, contraste e leitor de ecrã';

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
  String get activityOverviewHelp =>
      'Resumo da atividade da equipa. Abra-o a partir do menu Atividade.';

  @override
  String get activityTimelineHelp =>
      'Todos os eventos por ordem. Abra-o a partir do menu Atividade.';

  @override
  String get activityMentionsHelp =>
      'Quem o mencionou e quando. Abra-o a partir do menu Atividade.';

  @override
  String get activityTasksHelp =>
      'As suas tarefas e o respetivo estado. Abra-o a partir do menu Atividade.';

  @override
  String get activityApprovalsHelp =>
      'Pedidos que precisam da sua decisão. Abra-o a partir do menu Atividade.';

  @override
  String get activityFilesHelp =>
      'Ficheiros alterados recentemente. Abra-o a partir do menu Atividade.';

  @override
  String get activityAgentsHelp =>
      'Estado de cada agente. Abra-o a partir do menu Atividade.';

  @override
  String get activityRunsHelp =>
      'Execuções recentes e os respetivos resultados. Abra-o a partir do menu Atividade.';

  @override
  String get activityMessagesHelp =>
      'Mensagens recentes da equipa. Abra-o a partir do menu Atividade.';

  @override
  String get activityNotificationsHelp =>
      'Alertas que precisam da sua atenção. Abra-o a partir do menu Atividade.';

  @override
  String get activitySearchHelp =>
      'Pesquisar em toda a atividade. Abra-o a partir do menu Atividade.';

  @override
  String get activitySavedHelp =>
      'Itens guardados para rever. Abra-o a partir do menu Atividade.';

  @override
  String get activityHelpHelp =>
      'Cada ecrã explicado em linguagem simples. Abra-o a partir do menu Atividade.';

  @override
  String get activityAccessibilityHelp =>
      'Zoom, contraste e leitor de ecrã. Abra-o a partir do menu Atividade.';

  @override
  String get activityDiagnosticsHelp =>
      'Saúde detalhada do sistema. Abra-o a partir do menu Atividade.';

  @override
  String get activityAuditLogHelp =>
      'Quem fez o quê e quando. Abra-o a partir do menu Atividade.';

  @override
  String get activityRelayActivityHelp =>
      'Estado da ligação e do relay. Abra-o a partir do menu Atividade.';

  @override
  String get activityTokenUsageHelp =>
      'Utilização de cada agente. Abra-o a partir do menu Atividade.';

  @override
  String get activityMergeQueueHelp =>
      'Fatias à espera de fusão. Abra-o a partir do menu Atividade.';

  @override
  String get activityGatesHelp =>
      'Resultados das portas de qualidade. Abra-o a partir do menu Atividade.';

  @override
  String get activityExportsHelp =>
      'Exportar atividade e relatórios. Abra-o a partir do menu Atividade.';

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
  String get knowledgeSearchHint =>
      'Pesquisar por nome, proprietário ou número da tarefa';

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
  String get knowledgeNewerVersion =>
      'Este ficheiro foi substituído por uma versão mais recente';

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
  String get knowledgeTooLargeToPreview =>
      'Demasiado grande para pré-visualizar aqui';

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
      many: 'Há $count minutos',
      one: 'Há 1 minuto',
      zero: 'Há 0 minutos',
    );
    return '$_temp0';
  }

  @override
  String knowledgeHoursAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Há $count horas',
      many: 'Há $count horas',
      one: 'Há 1 hora',
      zero: 'Há 0 horas',
    );
    return '$_temp0';
  }

  @override
  String knowledgeDaysAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Há $count dias',
      many: 'Há $count dias',
      one: 'Há 1 dia',
      zero: 'Há 0 dias',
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
  String get knowledgePreviewUnavailable =>
      'Não foi possível carregar a pré-visualização';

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
  String get homeLeaderTask =>
      'Aplica cada estilo e recurso ao nosso trabalho e transforma o inventário em valor real no Majlis.';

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
  String get routerProModeOffSubtitle =>
      'Apenas a superfície simples — ative-a para os ecrãs profundos';

  @override
  String get routerProTools => 'Ferramentas Pro';

  @override
  String get routerProToolsBody =>
      'Os ecrãs de profundidade chegam com as suas fatias';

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
  String get homeMemberTaskAwaitingReview =>
      'À espera de revisão de não executor';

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

  @override
  String get decisionInboxTitle => 'Decisões';

  @override
  String get decisionInboxEmptyTitle => 'Tudo em dia';

  @override
  String get decisionInboxEmptyDetail => 'Nada espera a sua resposta.';

  @override
  String get decisionInboxApprove => 'Aprovar';

  @override
  String get decisionInboxReject => 'Rejeitar';

  @override
  String get decisionInboxUrgencyLow => 'Baixa';

  @override
  String get decisionInboxUrgencyNormal => 'Normal';

  @override
  String get decisionInboxUrgencyHigh => 'Alta';

  @override
  String decisionInboxPendingCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count aguardando uma decisão',
      many: '$count aguardando uma decisão',
      one: '1 aguardando uma decisão',
      zero: '0 aguardando uma decisão',
    );
    return '$_temp0';
  }

  @override
  String get relayConfigTitle => 'Definições do relé';

  @override
  String get relayEndpoint => 'Endpoint do relé (https)';

  @override
  String get relayEnqueueToken => 'Token de envio';

  @override
  String get relayPollToken => 'Token de receção';

  @override
  String get relayAckToken => 'Token de confirmação';

  @override
  String get relaySave => 'Guardar relé';

  @override
  String get relayClear => 'Limpar relé';

  @override
  String get relayClearConfirmBody =>
      'Remover deste dispositivo o endpoint e os tokens do relé guardados? Terá de os introduzir novamente para usar um relé.';

  @override
  String get relaySaved => 'Relé guardado. Será usado ao reiniciar a app.';

  @override
  String get relayCleared =>
      'Relé limpo. Ao reiniciar a app será usado o loopback local.';

  @override
  String get relayInvalid =>
      'Verifique o endpoint e os tokens: é necessário um endpoint https e os três tokens.';

  @override
  String get relayLoadFailed =>
      'Não foi possível ler nem guardar as definições do relé neste dispositivo.';

  @override
  String get relayRestartNote =>
      'Guardado apenas no cofre seguro deste dispositivo. As alterações aplicam-se ao reiniciar a app.';

  @override
  String get chatRelayNotice =>
      'O seu chat por relé: as mensagens são seladas neste dispositivo e enviadas pelo seu relé configurado';

  @override
  String get peerPairingTitle => 'Emparelhamento do par';

  @override
  String get peerYourCode =>
      'O seu código de emparelhamento (seguro para partilhar)';

  @override
  String get peerYourFingerprint => 'A sua impressão digital';

  @override
  String get peerCodeLabel => 'Código de emparelhamento do par';

  @override
  String get peerSave => 'Emparelhar par';

  @override
  String get peerClear => 'Remover emparelhamento';

  @override
  String get peerClearConfirmBody =>
      'Remover deste dispositivo o emparelhamento guardado? Precisará novamente do código de emparelhamento do outro dispositivo.';

  @override
  String get peerSaved =>
      'Par emparelhado. Ao reiniciar a aplicação, a conversa com o par será usada se o seu relé estiver configurado.';

  @override
  String get peerCleared =>
      'Emparelhamento removido. A conversa consigo mesmo será usada ao reiniciar a aplicação.';

  @override
  String get peerInvalid =>
      'Verifique o código de emparelhamento: deve ser o código completo do dispositivo do par, não o seu.';

  @override
  String get peerLoadFailed =>
      'Não foi possível ler nem guardar o emparelhamento neste dispositivo.';

  @override
  String get peerRestartNote =>
      'Guardado apenas no cofre seguro deste dispositivo. As alterações aplicam-se ao reiniciar a aplicação, e a conversa com o par também precisa do seu relé configurado. Compare as impressões digitais com o seu par por um canal de confiança. Ambos os dispositivos devem usar o mesmo relé.';

  @override
  String get peerPairedFingerprint => 'Impressão digital do par emparelhado';

  @override
  String get chatPeerNotice =>
      'Conversa com o par: as mensagens são seladas neste dispositivo para o seu par emparelhado e enviadas pelo seu relé configurado';
}
