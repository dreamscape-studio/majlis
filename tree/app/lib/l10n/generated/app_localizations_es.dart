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
}
