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
  String get home => 'Inicio';

  @override
  String get agents => 'Agentes';

  @override
  String get tasks => 'Tareas';

  @override
  String get knowledge => 'Conocimiento';

  @override
  String get settings => 'Ajustes';

  @override
  String get ambassador => 'Embajador';

  @override
  String get addAgent => 'Añadir agente';

  @override
  String get search => 'Buscar';

  @override
  String get save => 'Guardar';

  @override
  String get cancel => 'Cancelar';

  @override
  String get delete => 'Eliminar';

  @override
  String get edit => 'Editar';

  @override
  String get done => 'Hecho';

  @override
  String get back => 'Atrás';

  @override
  String get next => 'Siguiente';

  @override
  String get loading => 'Cargando…';

  @override
  String get errorGeneric => 'Algo salió mal';

  @override
  String get emptyState => 'Aún no hay nada aquí';

  @override
  String get retry => 'Reintentar';

  @override
  String get signIn => 'Iniciar sesión';

  @override
  String get signOut => 'Cerrar sesión';

  @override
  String get profile => 'Perfil';

  @override
  String get notifications => 'Notificaciones';

  @override
  String get language => 'Idioma';

  @override
  String get theme => 'Tema';

  @override
  String get simpleMode => 'Simple';

  @override
  String get proMode => 'Pro';

  @override
  String get statusOnline => 'En línea';

  @override
  String get statusOffline => 'Sin conexión';

  @override
  String get statusBusy => 'Ocupado';

  @override
  String get waiting => 'Esperando';

  @override
  String get connected => 'Conectado';

  @override
  String get disconnected => 'Desconectado';

  @override
  String get confirm => 'Confirmar';

  @override
  String get close => 'Cerrar';

  @override
  String get help => 'Ayuda';

  @override
  String get about => 'Acerca de';

  @override
  String version(String version) {
    return 'Versión $version';
  }

  @override
  String welcomeUser(String name) {
    return 'Te damos la bienvenida, $name';
  }

  @override
  String taskCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count tareas',
      many: '$count tareas',
      one: '1 tarea',
      zero: 'Sin tareas',
    );
    return '$_temp0';
  }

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
  String get chatSendFailed => 'No se pudo enviar';

  @override
  String get chatFailedToOpen => 'Mensajes que no se pudieron abrir';

  @override
  String get chatProEnvelope => 'Sobre sellado';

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
  String get activityApprovalsSubtitle => 'Solicitudes que necesitan tu decisión';

  @override
  String get activityFilesSubtitle => 'Archivos modificados recientemente';

  @override
  String get activityAgentsSubtitle => 'Estado de cada agente';

  @override
  String get activityRunsSubtitle => 'Ejecuciones recientes y sus resultados';

  @override
  String get activityMessagesSubtitle => 'Últimos mensajes del equipo';

  @override
  String get activityNotificationsSubtitle => 'Alertas que necesitan tu atención';

  @override
  String get activitySearchSubtitle => 'Busca en toda la actividad';

  @override
  String get activitySavedSubtitle => 'Elementos guardados para volver';

  @override
  String get activityHelpSubtitle => 'Cada pantalla explicada en lenguaje sencillo';

  @override
  String get activityAccessibilitySubtitle => 'Zoom, contraste y lector de pantalla';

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
  String get activityOverviewHelp => 'Resumen de la actividad del equipo. Ábrela desde el menú Actividad.';

  @override
  String get activityTimelineHelp => 'Todos los eventos en orden. Ábrela desde el menú Actividad.';

  @override
  String get activityMentionsHelp => 'Quién te mencionó y cuándo. Ábrela desde el menú Actividad.';

  @override
  String get activityTasksHelp => 'Tus tareas y su estado. Ábrela desde el menú Actividad.';

  @override
  String get activityApprovalsHelp => 'Solicitudes que necesitan tu decisión. Ábrela desde el menú Actividad.';

  @override
  String get activityFilesHelp => 'Archivos modificados recientemente. Ábrela desde el menú Actividad.';

  @override
  String get activityAgentsHelp => 'Estado de cada agente. Ábrela desde el menú Actividad.';

  @override
  String get activityRunsHelp => 'Ejecuciones recientes y sus resultados. Ábrela desde el menú Actividad.';

  @override
  String get activityMessagesHelp => 'Últimos mensajes del equipo. Ábrela desde el menú Actividad.';

  @override
  String get activityNotificationsHelp => 'Alertas que necesitan tu atención. Ábrela desde el menú Actividad.';

  @override
  String get activitySearchHelp => 'Busca en toda la actividad. Ábrela desde el menú Actividad.';

  @override
  String get activitySavedHelp => 'Elementos guardados para volver. Ábrela desde el menú Actividad.';

  @override
  String get activityHelpHelp => 'Cada pantalla explicada en lenguaje sencillo. Ábrela desde el menú Actividad.';

  @override
  String get activityAccessibilityHelp => 'Zoom, contraste y lector de pantalla. Ábrela desde el menú Actividad.';

  @override
  String get activityDiagnosticsHelp => 'Salud detallada del sistema. Ábrela desde el menú Actividad.';

  @override
  String get activityAuditLogHelp => 'Quién hizo qué y cuándo. Ábrela desde el menú Actividad.';

  @override
  String get activityRelayActivityHelp => 'Estado de la conexión y el relé. Ábrela desde el menú Actividad.';

  @override
  String get activityTokenUsageHelp => 'Uso de cada agente. Ábrela desde el menú Actividad.';

  @override
  String get activityMergeQueueHelp => 'Partes en espera de fusión. Ábrela desde el menú Actividad.';

  @override
  String get activityGatesHelp => 'Resultados de las puertas de calidad. Ábrela desde el menú Actividad.';

  @override
  String get activityExportsHelp => 'Exporta la actividad y los informes. Ábrela desde el menú Actividad.';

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
  String get knowledgeSearchHint => 'Buscar por nombre, propietario o número de tarea';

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
  String get knowledgeNewerVersion => 'Este archivo fue reemplazado por una versión más reciente';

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
  String get knowledgeTooLargeToPreview => 'Demasiado grande para vista previa aquí';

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
      one: 'Hace 1 minuto',
      zero: 'Hace 0 minutos',
      many: 'Hace $count minutos',
    );
    return '$_temp0';
  }

  @override
  String knowledgeHoursAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Hace $count horas',
      one: 'Hace 1 hora',
      zero: 'Hace 0 horas',
      many: 'Hace $count horas',
    );
    return '$_temp0';
  }

  @override
  String knowledgeDaysAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Hace $count días',
      one: 'Hace 1 día',
      zero: 'Hace 0 días',
      many: 'Hace $count días',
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
  String get homeLeaderTask => 'Aplica cada estilo y recurso a nuestro trabajo y convierte el inventario en valor real en Majlis.';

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
  String get routerProModeOnSubtitle => 'Las pantallas profundas están abiertas';

  @override
  String get routerProModeOffSubtitle => 'Solo la superficie simple: actívalo para las pantallas profundas';

  @override
  String get routerProTools => 'Herramientas Pro';

  @override
  String get routerProToolsBody => 'Las pantallas de profundidad llegan con sus partes';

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
  String get homeMemberTaskReview => 'Revisando los fragmentos de Majlis antes de fusionar';

  @override
  String get homeMemberTaskGuide => 'Preparando la guía de la app y las pruebas';

  @override
  String get homeMemberTaskAwaitingReview => 'Esperando revisión de un no ejecutor';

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
