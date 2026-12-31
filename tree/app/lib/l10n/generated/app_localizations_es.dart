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
}
