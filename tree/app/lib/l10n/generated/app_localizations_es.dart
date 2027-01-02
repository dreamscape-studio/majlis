// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for Spanish Castilian (`es`).
class AppLocalizationsEs extends AppLocalizations {
  AppLocalizationsEs([String locale = 'es']) : super(locale);

  @override
  String get appName => 'Majlis';

  @override
  String get knowledge => 'Conocimiento';

  @override
  String get settings => 'Ajustes';

  @override
  String get cancel => 'Cancelar';

  @override
  String get retry => 'Reintentar';

  @override
  String get simpleMode => 'Simple';

  @override
  String get proMode => 'Pro';

  @override
  String get statusOnline => 'En línea';

  @override
  String get statusBusy => 'Ocupado';

  @override
  String get waiting => 'Esperando';

  @override
  String get chatTitle => 'Chat';

  @override
  String get chatMessages => 'Mensajes';

  @override
  String get chatLoopbackNotice =>
      'Chat local en bucle: los mensajes se sellan y se abren en este dispositivo mediante el relé local';

  @override
  String get chatEmpty => 'Aún no hay mensajes: escribe el primero';

  @override
  String get chatComposeHint => 'Escribe un mensaje…';

  @override
  String get chatSend => 'Enviar';

  @override
  String get chatRefresh => 'Actualizar';

  @override
  String get chatRefreshFailed => 'No se pudo actualizar. Inténtalo de nuevo.';

  @override
  String get chatSendFailed => 'No se pudo enviar';

  @override
  String get chatMessageTooLarge =>
      'Mensaje demasiado grande para enviar. Acórtalo e inténtalo de nuevo.';

  @override
  String get identityLoadFailed =>
      'No se pudo cargar la identidad de este dispositivo. Inténtalo de nuevo.';

  @override
  String get chatStorageLoadFailed =>
      'No se pudieron cargar los datos de chat guardados de este dispositivo. Inténtalo de nuevo.';

  @override
  String get chatFailedToOpen => 'Mensajes que no se pudieron abrir';

  @override
  String get chatProEnvelope => 'Sobre sellado';

  @override
  String chatDeadLetterCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count mensajes no se pudieron enviar',
      many: '$count mensajes no se pudieron enviar',
      one: '1 mensaje no se pudo enviar',
      zero: 'Ningún mensaje no se pudo enviar',
    );
    return '$_temp0';
  }

  @override
  String get chatDeadLetterRetryFailed => 'Sigue sin poder enviarse';

  @override
  String get chatDeadLetterPermanent =>
      'Este mensaje no se puede enviar tal como está. Reintentar no ayudará; puedes descartarlo.';

  @override
  String get chatDeadLetterAbandon => 'Descartar';

  @override
  String get chatDeadLetterAbandonBody =>
      '¿Descartar este mensaje para siempre? No se enviará.';

  @override
  String get chatDeadLetterAbandonFailed =>
      'No se pudo descartar. Inténtalo de nuevo.';

  @override
  String get activityTitle => 'Actividad';

  @override
  String get activityEmpty => 'Aún no hay actividad aquí';

  @override
  String activityError(String error) {
    return 'Se produjo un error: $error';
  }

  @override
  String get activityOverviewTitle => 'Vista general';

  @override
  String get activityTimelineTitle => 'Cronología';

  @override
  String get activityMentionsTitle => 'Menciones';

  @override
  String get activityTasksTitle => 'Tareas';

  @override
  String get activityApprovalsTitle => 'Aprobaciones';

  @override
  String get activityFilesTitle => 'Archivos';

  @override
  String get activityAgentsTitle => 'Agentes';

  @override
  String get activityRunsTitle => 'Ejecuciones';

  @override
  String get activityMessagesTitle => 'Mensajes';

  @override
  String get activityNotificationsTitle => 'Notificaciones';

  @override
  String get activitySearchTitle => 'Buscar actividad';

  @override
  String get activitySavedTitle => 'Guardados';

  @override
  String get activityHelpTitle => 'Ayuda';

  @override
  String get activityAccessibilityTitle => 'Accesibilidad';

  @override
  String get activityDiagnosticsTitle => 'Diagnósticos';

  @override
  String get activityAuditLogTitle => 'Registro de auditoría';

  @override
  String get activityRelayActivityTitle => 'Actividad del relé';

  @override
  String get activityTokenUsageTitle => 'Uso de tokens';

  @override
  String get activityMergeQueueTitle => 'Cola de fusión';

  @override
  String get activityGatesTitle => 'Controles de calidad';

  @override
  String get activityExportsTitle => 'Exportaciones';

  @override
  String get activityOverviewSubtitle => 'Resumen de la actividad del equipo';

  @override
  String get activityTimelineSubtitle => 'Todos los eventos en orden';

  @override
  String get activityMentionsSubtitle => 'Quién te mencionó y cuándo';

  @override
  String get activityTasksSubtitle => 'Tus tareas y su estado';

  @override
  String get activityApprovalsSubtitle =>
      'Solicitudes que necesitan tu decisión';

  @override
  String get activityFilesSubtitle => 'Archivos modificados recientemente';

  @override
  String get activityAgentsSubtitle => 'Estado de cada agente';

  @override
  String get activityRunsSubtitle => 'Ejecuciones recientes y sus resultados';

  @override
  String get activityMessagesSubtitle => 'Últimos mensajes del equipo';

  @override
  String get activityNotificationsSubtitle =>
      'Alertas que necesitan tu atención';

  @override
  String get activitySearchSubtitle => 'Busca en toda la actividad';

  @override
  String get activitySavedSubtitle => 'Elementos guardados para volver';

  @override
  String get activityHelpSubtitle =>
      'Cada pantalla explicada en lenguaje sencillo';

  @override
  String get activityAccessibilitySubtitle =>
      'Zoom, contraste y lector de pantalla';

  @override
  String get activityDiagnosticsSubtitle => 'Salud detallada del sistema';

  @override
  String get activityAuditLogSubtitle => 'Quién hizo qué y cuándo';

  @override
  String get activityRelayActivitySubtitle => 'Estado de la conexión y el relé';

  @override
  String get activityTokenUsageSubtitle => 'Uso de cada agente';

  @override
  String get activityMergeQueueSubtitle => 'Partes en espera de fusión';

  @override
  String get activityGatesSubtitle => 'Resultados de las puertas de calidad';

  @override
  String get activityExportsSubtitle => 'Exporta la actividad y los informes';

  @override
  String get activityOverviewHelp =>
      'Resumen de la actividad del equipo. Ábrela desde el menú Actividad.';

  @override
  String get activityTimelineHelp =>
      'Todos los eventos en orden. Ábrela desde el menú Actividad.';

  @override
  String get activityMentionsHelp =>
      'Quién te mencionó y cuándo. Ábrela desde el menú Actividad.';

  @override
  String get activityTasksHelp =>
      'Tus tareas y su estado. Ábrela desde el menú Actividad.';

  @override
  String get activityApprovalsHelp =>
      'Solicitudes que necesitan tu decisión. Ábrela desde el menú Actividad.';

  @override
  String get activityFilesHelp =>
      'Archivos modificados recientemente. Ábrela desde el menú Actividad.';

  @override
  String get activityAgentsHelp =>
      'Estado de cada agente. Ábrela desde el menú Actividad.';

  @override
  String get activityRunsHelp =>
      'Ejecuciones recientes y sus resultados. Ábrela desde el menú Actividad.';

  @override
  String get activityMessagesHelp =>
      'Últimos mensajes del equipo. Ábrela desde el menú Actividad.';

  @override
  String get activityNotificationsHelp =>
      'Alertas que necesitan tu atención. Ábrela desde el menú Actividad.';

  @override
  String get activitySearchHelp =>
      'Busca en toda la actividad. Ábrela desde el menú Actividad.';

  @override
  String get activitySavedHelp =>
      'Elementos guardados para volver. Ábrela desde el menú Actividad.';

  @override
  String get activityHelpHelp =>
      'Cada pantalla explicada en lenguaje sencillo. Ábrela desde el menú Actividad.';

  @override
  String get activityAccessibilityHelp =>
      'Zoom, contraste y lector de pantalla. Ábrela desde el menú Actividad.';

  @override
  String get activityDiagnosticsHelp =>
      'Salud detallada del sistema. Ábrela desde el menú Actividad.';

  @override
  String get activityAuditLogHelp =>
      'Quién hizo qué y cuándo. Ábrela desde el menú Actividad.';

  @override
  String get activityRelayActivityHelp =>
      'Estado de la conexión y el relé. Ábrela desde el menú Actividad.';

  @override
  String get activityTokenUsageHelp =>
      'Uso de cada agente. Ábrela desde el menú Actividad.';

  @override
  String get activityMergeQueueHelp =>
      'Partes en espera de fusión. Ábrela desde el menú Actividad.';

  @override
  String get activityGatesHelp =>
      'Resultados de las puertas de calidad. Ábrela desde el menú Actividad.';

  @override
  String get activityExportsHelp =>
      'Exporta la actividad y los informes. Ábrela desde el menú Actividad.';

  @override
  String activityScreenPosition(int index, int total) {
    return 'Pantalla $index de $total';
  }

  @override
  String get activitySimpleModeSemantics => 'Modo simple';

  @override
  String get activityProModeSemantics => 'Modo pro';

  @override
  String get knowledgeTitle => 'Conocimiento y archivos';

  @override
  String get knowledgeSearchHint =>
      'Buscar por nombre, propietario o número de tarea';

  @override
  String get knowledgeEmpty => 'Aún no hay archivos';

  @override
  String knowledgeNoResults(String query) {
    return 'Sin resultados para «$query»';
  }

  @override
  String get knowledgeClearSearch => 'Borrar búsqueda';

  @override
  String get knowledgeLoading => 'Cargando conocimiento…';

  @override
  String knowledgeOffline(String time) {
    return 'Sin conexión — última copia guardada de $time';
  }

  @override
  String knowledgeUpdated(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Actualizado, $count elementos',
      many: 'Actualizado, $count elementos',
      one: 'Actualizado, 1 elemento',
      zero: 'Actualizado, 0 elementos',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeReplaced => 'Reemplazado';

  @override
  String get knowledgeNew => 'Nuevo';

  @override
  String knowledgeUploading(int percent) {
    return 'Subiendo $percent%';
  }

  @override
  String get knowledgeUploadFailed => 'Error al subir';

  @override
  String get knowledgeDownload => 'Descargar';

  @override
  String get knowledgeCopyName => 'Copiar nombre';

  @override
  String get knowledgeCopyId => 'Copiar ID';

  @override
  String get knowledgeCopied => 'Copiado';

  @override
  String get knowledgeNewerVersion =>
      'Este archivo fue reemplazado por una versión más reciente';

  @override
  String get knowledgeReload => 'Recargar';

  @override
  String knowledgeUsage(String used, String total) {
    return '$used de $total';
  }

  @override
  String get knowledgeFilterAll => 'Todos';

  @override
  String get knowledgeFilterMine => 'Mis archivos';

  @override
  String get knowledgeFilterStatus => 'Archivos de estado';

  @override
  String get knowledgeFilterDeliveries => 'Entregas';

  @override
  String get knowledgeFilterImages => 'Imágenes';

  @override
  String get knowledgeFilterLinksNotes => 'Enlaces y notas';

  @override
  String get knowledgeSortNewest => 'Cambiados recientemente';

  @override
  String get knowledgeSortName => 'Nombre A–Z';

  @override
  String get knowledgeSortLargest => 'Más grandes primero';

  @override
  String get knowledgeSortOldest => 'Más antiguos primero';

  @override
  String get knowledgeShowAll => 'Mostrar todo';

  @override
  String get knowledgeUpdatesAvailable => 'Actualizaciones disponibles';

  @override
  String get knowledgeNoPermission => 'Sin permiso para abrir este elemento';

  @override
  String get knowledgeCancelUpload => 'Cancelar subida';

  @override
  String get knowledgeRemoveLocal => 'Quitar de la lista local';

  @override
  String get knowledgeTooLargeToPreview =>
      'Demasiado grande para vista previa aquí';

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
  String get knowledgeNoNew => 'Nada nuevo';

  @override
  String get knowledgeFilterEmpty => 'Sin elementos en este filtro';

  @override
  String knowledgeOpenExternal(String host) {
    return 'Abrir enlace externo: $host';
  }

  @override
  String get knowledgeView => 'Ver';

  @override
  String get knowledgeRefresh => 'Actualizar';

  @override
  String knowledgeCachedError(String reason, String time) {
    return 'No se pudo actualizar: $reason — se muestra la copia guardada de $time';
  }

  @override
  String get knowledgeJustNow => 'Ahora mismo';

  @override
  String knowledgeMinutesAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Hace $count minutos',
      many: 'Hace $count minutos',
      one: 'Hace 1 minuto',
      zero: 'Hace 0 minutos',
    );
    return '$_temp0';
  }

  @override
  String knowledgeHoursAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Hace $count horas',
      many: 'Hace $count horas',
      one: 'Hace 1 hora',
      zero: 'Hace 0 horas',
    );
    return '$_temp0';
  }

  @override
  String knowledgeDaysAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Hace $count días',
      many: 'Hace $count días',
      one: 'Hace 1 día',
      zero: 'Hace 0 días',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeSortBy => 'Ordenar por';

  @override
  String get knowledgeFileType => 'Tipo de archivo';

  @override
  String get knowledgeAddedOn => 'Añadido el';

  @override
  String get knowledgeUnavailableHere => 'No disponible aquí';

  @override
  String get knowledgePreviewUnavailable => 'No se pudo cargar la vista previa';

  @override
  String get knowledgeProSection => 'Pro';

  @override
  String get knowledgeIdLabel => 'ID';

  @override
  String get knowledgeHashLabel => 'SHA-256';

  @override
  String get knowledgeDetailNotFound => 'Este elemento ya no existe';

  @override
  String get knowledgeLoadMore => 'Cargar más';

  @override
  String knowledgeShowingCount(int visible, int total) {
    return 'Mostrando $visible de $total';
  }

  @override
  String knowledgeStaleCache(String time) {
    return 'La copia guardada de $time puede estar desactualizada';
  }

  @override
  String get homeTitle => 'Majlis — tu equipo';

  @override
  String get homeLeader => 'El líder';

  @override
  String get homeLeaderRole => 'Dirige el equipo y revisa';

  @override
  String get homeWorkingNow => 'Trabajando ahora';

  @override
  String get homeLeaderTask =>
      'Aplica cada estilo y recurso a nuestro trabajo y convierte el inventario en valor real en Majlis.';

  @override
  String get homeProgressLabel => 'Progreso de la tarea de implementación';

  @override
  String homeProgressGates(int percent, int passed, int total) {
    return '$percent% — controles $passed/$total';
  }

  @override
  String get homeTeamMembers => 'Miembros del equipo';

  @override
  String homeTeamSummary(int count) {
    return '$count agentes — todos con tareas numeradas';
  }

  @override
  String get homeNewTask => 'Nueva tarea';

  @override
  String get homeNavTeam => 'Equipo';

  @override
  String get routerProMode => 'Modo Pro';

  @override
  String get routerProModeOnSubtitle =>
      'Las pantallas profundas están abiertas';

  @override
  String get routerProModeOffSubtitle =>
      'Solo la superficie simple: actívalo para las pantallas profundas';

  @override
  String get routerProTools => 'Herramientas Pro';

  @override
  String get routerProToolsBody =>
      'Las pantallas de profundidad llegan con sus partes';

  @override
  String get routerNotFound => 'Esta página no existe';

  @override
  String get routerBackToTeam => 'Volver al equipo';

  @override
  String get homeLeaderInitial => 'L';

  @override
  String get homeStateWorking => 'Ejecutando';

  @override
  String get homeStateThinking => 'Pensando';

  @override
  String get homeStateWaiting => 'Esperando';

  @override
  String get activityStubTitle => 'Datos de ejemplo';

  @override
  String get activityStubDetail => 'Datos de prueba: no es actividad real.';

  @override
  String get homeMemberTaskReview =>
      'Revisando los fragmentos de Majlis antes de fusionar';

  @override
  String get homeMemberTaskGuide =>
      'Preparando la guía de la app y las pruebas';

  @override
  String get homeMemberTaskAwaitingReview =>
      'Esperando revisión de un no ejecutor';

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
  String get decisionInboxTitle => 'Decisiones';

  @override
  String get decisionInboxEmptyTitle => 'Todo despejado';

  @override
  String get decisionInboxEmptyDetail => 'Nada espera tu respuesta.';

  @override
  String get decisionInboxApprove => 'Aprobar';

  @override
  String get decisionInboxReject => 'Rechazar';

  @override
  String get decisionInboxUrgencyLow => 'Baja';

  @override
  String get decisionInboxUrgencyNormal => 'Normal';

  @override
  String get decisionInboxUrgencyHigh => 'Alta';

  @override
  String decisionInboxPendingCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count esperando una decisión',
      many: '$count esperando una decisión',
      one: '1 esperando una decisión',
      zero: '0 esperando una decisión',
    );
    return '$_temp0';
  }

  @override
  String get relayConfigTitle => 'Ajustes del relé';

  @override
  String get relayEndpoint => 'Endpoint del relé (https)';

  @override
  String get relayEnqueueToken => 'Token de envío';

  @override
  String get relayPollToken => 'Token de recepción';

  @override
  String get relayAckToken => 'Token de confirmación';

  @override
  String get relaySave => 'Guardar relé';

  @override
  String get relayClear => 'Borrar relé';

  @override
  String get relayClearConfirmBody =>
      '¿Quitar de este dispositivo el extremo y los tokens del relé guardados? Tendrás que introducirlos de nuevo para usar un relé.';

  @override
  String get relaySaved => 'Relé guardado. Se usará al reiniciar la app.';

  @override
  String get relayCleared =>
      'Relé borrado. Al reiniciar la app se usará el bucle local.';

  @override
  String get relayInvalid =>
      'Revisa el endpoint y los tokens: se requiere un endpoint https y los tres tokens.';

  @override
  String get relayLoadFailed =>
      'No se pudieron leer ni guardar los ajustes del relé en este dispositivo.';

  @override
  String get relayRestartNote =>
      'Guardado solo en el almacén seguro de este dispositivo. Los cambios se aplican al reiniciar la app.';

  @override
  String get chatRelayNotice =>
      'Tu chat por relé: los mensajes se sellan en este dispositivo y se envían por tu relé configurado';

  @override
  String get peerPairingTitle => 'Emparejamiento del par';

  @override
  String get peerYourCode =>
      'Tu código de emparejamiento (seguro de compartir)';

  @override
  String get peerYourFingerprint => 'Tu huella';

  @override
  String get peerCodeLabel => 'Código de emparejamiento del par';

  @override
  String get peerSave => 'Emparejar par';

  @override
  String get peerClear => 'Quitar emparejamiento';

  @override
  String get peerClearConfirmBody =>
      '¿Quitar de este dispositivo el emparejamiento guardado? Necesitarás de nuevo el código de emparejamiento del otro dispositivo.';

  @override
  String get peerSaved =>
      'Par emparejado. Al reiniciar la aplicación, el chat con el par se usará si tu relé está configurado.';

  @override
  String get peerCleared =>
      'Emparejamiento quitado. El chat contigo mismo se usará al reiniciar la aplicación.';

  @override
  String get peerInvalid =>
      'Comprueba el código de emparejamiento: debe ser el código completo del dispositivo del par, no el tuyo.';

  @override
  String get peerLoadFailed =>
      'No se pudo leer ni guardar el emparejamiento en este dispositivo.';

  @override
  String get peerRestartNote =>
      'Guardado solo en el almacén seguro de este dispositivo. Los cambios se aplican al reiniciar la aplicación, y el chat con el par también necesita tu relé configurado. Compara las huellas con tu par por un canal de confianza. Ambos dispositivos deben usar el mismo relé.';

  @override
  String get peerPairedFingerprint => 'Huella del par emparejado';

  @override
  String get chatPeerNotice =>
      'Chat con el par: los mensajes se sellan en este dispositivo para tu par emparejado y se envían por tu relé configurado';
}
