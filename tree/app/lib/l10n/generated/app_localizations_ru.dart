// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for Russian (`ru`).
class AppLocalizationsRu extends AppLocalizations {
  AppLocalizationsRu([String locale = 'ru']) : super(locale);

  @override
  String get appName => 'Majlis';

  @override
  String get home => 'Главная';

  @override
  String get agents => 'Агенты';

  @override
  String get tasks => 'Задачи';

  @override
  String get knowledge => 'Знания';

  @override
  String get settings => 'Настройки';

  @override
  String get ambassador => 'Посол';

  @override
  String get addAgent => 'Добавить агента';

  @override
  String get search => 'Поиск';

  @override
  String get save => 'Сохранить';

  @override
  String get cancel => 'Отмена';

  @override
  String get delete => 'Удалить';

  @override
  String get edit => 'Изменить';

  @override
  String get done => 'Готово';

  @override
  String get back => 'Назад';

  @override
  String get next => 'Далее';

  @override
  String get loading => 'Загрузка…';

  @override
  String get errorGeneric => 'Что-то пошло не так';

  @override
  String get emptyState => 'Здесь пока пусто';

  @override
  String get retry => 'Повторить';

  @override
  String get signIn => 'Войти';

  @override
  String get signOut => 'Выйти';

  @override
  String get profile => 'Профиль';

  @override
  String get notifications => 'Уведомления';

  @override
  String get language => 'Язык';

  @override
  String get theme => 'Тема';

  @override
  String get simpleMode => 'Простой';

  @override
  String get proMode => 'Про';

  @override
  String get statusOnline => 'Онлайн';

  @override
  String get statusOffline => 'Офлайн';

  @override
  String get statusBusy => 'Занят';

  @override
  String get waiting => 'Ожидание';

  @override
  String get connected => 'Подключено';

  @override
  String get disconnected => 'Отключено';

  @override
  String get confirm => 'Подтвердить';

  @override
  String get close => 'Закрыть';

  @override
  String get help => 'Справка';

  @override
  String get about => 'О программе';

  @override
  String version(String version) {
    return 'Версия $version';
  }

  @override
  String welcomeUser(String name) {
    return 'Добро пожаловать, $name';
  }

  @override
  String taskCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count задачи',
      one: '$count задача',
      many: '$count задач',
      few: '$count задачи',
      zero: 'Нет задач',
    );
    return '$_temp0';
  }

  @override
  String get chatTitle => 'Чат';

  @override
  String get chatMessages => 'Сообщения';

  @override
  String get chatLoopbackNotice =>
      'Локальный чат (loopback): сообщения запечатываются и открываются на этом устройстве через локальный ретранслятор';

  @override
  String get chatEmpty => 'Сообщений пока нет — напишите первое';

  @override
  String get chatComposeHint => 'Написать сообщение…';

  @override
  String get chatSend => 'Отправить';

  @override
  String get chatRefresh => 'Обновить';

  @override
  String get chatSendFailed => 'Не удалось отправить';

  @override
  String get chatFailedToOpen => 'Сообщения, которые не удалось открыть';

  @override
  String get chatProEnvelope => 'Запечатанный конверт';

  @override
  String get activityTitle => 'Активность';

  @override
  String get activityEmpty => 'Здесь пока нет активности';

  @override
  String activityError(String error) {
    return 'Произошла ошибка: $error';
  }

  @override
  String get activityOverviewTitle => 'Обзор';

  @override
  String get activityTimelineTitle => 'Хронология';

  @override
  String get activityMentionsTitle => 'Упоминания';

  @override
  String get activityTasksTitle => 'Задачи';

  @override
  String get activityApprovalsTitle => 'Согласования';

  @override
  String get activityFilesTitle => 'Файлы';

  @override
  String get activityAgentsTitle => 'Агенты';

  @override
  String get activityRunsTitle => 'Запуски';

  @override
  String get activityMessagesTitle => 'Сообщения';

  @override
  String get activityNotificationsTitle => 'Уведомления';

  @override
  String get activitySearchTitle => 'Поиск активности';

  @override
  String get activitySavedTitle => 'Сохранённое';

  @override
  String get activityHelpTitle => 'Справка';

  @override
  String get activityAccessibilityTitle => 'Доступность';

  @override
  String get activityDiagnosticsTitle => 'Диагностика';

  @override
  String get activityAuditLogTitle => 'Журнал аудита';

  @override
  String get activityRelayActivityTitle => 'Активность ретранслятора';

  @override
  String get activityTokenUsageTitle => 'Использование токенов';

  @override
  String get activityMergeQueueTitle => 'Очередь слияния';

  @override
  String get activityGatesTitle => 'Проверки качества';

  @override
  String get activityExportsTitle => 'Экспорт';

  @override
  String get activityOverviewSubtitle => 'Сводка активности команды';

  @override
  String get activityTimelineSubtitle => 'Все события по порядку';

  @override
  String get activityMentionsSubtitle => 'Кто упомянул вас и когда';

  @override
  String get activityTasksSubtitle => 'Ваши задачи и их статус';

  @override
  String get activityApprovalsSubtitle => 'Запросы, требующие вашего решения';

  @override
  String get activityFilesSubtitle => 'Недавно изменённые файлы';

  @override
  String get activityAgentsSubtitle => 'Статус каждого агента';

  @override
  String get activityRunsSubtitle => 'Недавние запуски и их результаты';

  @override
  String get activityMessagesSubtitle => 'Последние сообщения команды';

  @override
  String get activityNotificationsSubtitle => 'Оповещения, требующие внимания';

  @override
  String get activitySearchSubtitle => 'Поиск по всей активности';

  @override
  String get activitySavedSubtitle => 'Сохранённые элементы для возврата';

  @override
  String get activityHelpSubtitle => 'Каждый экран простым языком';

  @override
  String get activityAccessibilitySubtitle => 'Масштаб, контраст и экранный диктор';

  @override
  String get activityDiagnosticsSubtitle => 'Подробное состояние системы';

  @override
  String get activityAuditLogSubtitle => 'Кто что сделал и когда';

  @override
  String get activityRelayActivitySubtitle => 'Статус соединения и ретрансляции';

  @override
  String get activityTokenUsageSubtitle => 'Использование по каждому агенту';

  @override
  String get activityMergeQueueSubtitle => 'Срезы, ожидающие слияния';

  @override
  String get activityGatesSubtitle => 'Результаты проверок качества';

  @override
  String get activityExportsSubtitle => 'Экспорт активности и отчётов';

  @override
  String get activityOverviewHelp => 'Сводка активности команды. Откройте её в меню «Активность».';

  @override
  String get activityTimelineHelp => 'Все события по порядку. Откройте её в меню «Активность».';

  @override
  String get activityMentionsHelp => 'Кто упомянул вас и когда. Откройте её в меню «Активность».';

  @override
  String get activityTasksHelp => 'Ваши задачи и их статус. Откройте её в меню «Активность».';

  @override
  String get activityApprovalsHelp => 'Запросы, требующие вашего решения. Откройте её в меню «Активность».';

  @override
  String get activityFilesHelp => 'Недавно изменённые файлы. Откройте её в меню «Активность».';

  @override
  String get activityAgentsHelp => 'Статус каждого агента. Откройте её в меню «Активность».';

  @override
  String get activityRunsHelp => 'Недавние запуски и их результаты. Откройте её в меню «Активность».';

  @override
  String get activityMessagesHelp => 'Последние сообщения команды. Откройте её в меню «Активность».';

  @override
  String get activityNotificationsHelp => 'Оповещения, требующие внимания. Откройте её в меню «Активность».';

  @override
  String get activitySearchHelp => 'Поиск по всей активности. Откройте её в меню «Активность».';

  @override
  String get activitySavedHelp => 'Сохранённые элементы для возврата. Откройте её в меню «Активность».';

  @override
  String get activityHelpHelp => 'Каждый экран простым языком. Откройте её в меню «Активность».';

  @override
  String get activityAccessibilityHelp => 'Масштаб, контраст и экранный диктор. Откройте её в меню «Активность».';

  @override
  String get activityDiagnosticsHelp => 'Подробное состояние системы. Откройте её в меню «Активность».';

  @override
  String get activityAuditLogHelp => 'Кто что сделал и когда. Откройте её в меню «Активность».';

  @override
  String get activityRelayActivityHelp => 'Статус соединения и ретрансляции. Откройте её в меню «Активность».';

  @override
  String get activityTokenUsageHelp => 'Использование по каждому агенту. Откройте её в меню «Активность».';

  @override
  String get activityMergeQueueHelp => 'Срезы, ожидающие слияния. Откройте её в меню «Активность».';

  @override
  String get activityGatesHelp => 'Результаты проверок качества. Откройте её в меню «Активность».';

  @override
  String get activityExportsHelp => 'Экспорт активности и отчётов. Откройте её в меню «Активность».';

  @override
  String activityScreenPosition(int index, int total) {
    return 'Экран $index из $total';
  }

  @override
  String get activitySimpleModeSemantics => 'Простой режим';

  @override
  String get activityProModeSemantics => 'Режим «Про»';

  @override
  String get knowledgeTitle => 'Знания и файлы';

  @override
  String get knowledgeSearchHint => 'Поиск по названию, владельцу или номеру задачи';

  @override
  String get knowledgeEmpty => 'Файлов пока нет';

  @override
  String knowledgeNoResults(String query) {
    return 'Нет результатов по запросу «$query»';
  }

  @override
  String get knowledgeClearSearch => 'Очистить поиск';

  @override
  String get knowledgeLoading => 'Загрузка знаний…';

  @override
  String knowledgeOffline(String time) {
    return 'Офлайн — последняя сохранённая копия от $time';
  }

  @override
  String knowledgeUpdated(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Обновлено, $count элемента',
      one: 'Обновлено, $count элемент',
      many: 'Обновлено, $count элементов',
      few: 'Обновлено, $count элемента',
      zero: 'Обновлено, 0 элементов',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeReplaced => 'Заменено';

  @override
  String get knowledgeNew => 'Новое';

  @override
  String knowledgeUploading(int percent) {
    return 'Отправка $percent%';
  }

  @override
  String get knowledgeUploadFailed => 'Не удалось отправить';

  @override
  String get knowledgeDownload => 'Скачать';

  @override
  String get knowledgeCopyName => 'Копировать название';

  @override
  String get knowledgeCopyId => 'Копировать ID';

  @override
  String get knowledgeCopied => 'Скопировано';

  @override
  String get knowledgeNewerVersion => 'Этот файл заменён более новой версией';

  @override
  String get knowledgeReload => 'Перезагрузить';

  @override
  String knowledgeUsage(String used, String total) {
    return '$used из $total';
  }

  @override
  String get knowledgeFilterAll => 'Все';

  @override
  String get knowledgeFilterMine => 'Мои файлы';

  @override
  String get knowledgeFilterStatus => 'Файлы состояния';

  @override
  String get knowledgeFilterDeliveries => 'Доставки';

  @override
  String get knowledgeFilterImages => 'Изображения';

  @override
  String get knowledgeFilterLinksNotes => 'Ссылки и заметки';

  @override
  String get knowledgeSortNewest => 'Недавно изменённые';

  @override
  String get knowledgeSortName => 'Имя А–Я';

  @override
  String get knowledgeSortLargest => 'Сначала крупные';

  @override
  String get knowledgeSortOldest => 'Сначала старые';

  @override
  String get knowledgeShowAll => 'Показать все';

  @override
  String get knowledgeUpdatesAvailable => 'Доступны обновления';

  @override
  String get knowledgeNoPermission => 'Нет разрешения открыть этот элемент';

  @override
  String get knowledgeCancelUpload => 'Отменить загрузку';

  @override
  String get knowledgeRemoveLocal => 'Убрать из локального списка';

  @override
  String get knowledgeTooLargeToPreview => 'Слишком большой для предпросмотра здесь';

  @override
  String knowledgeSearchResultsCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count результата',
      one: '$count результат',
      many: '$count результатов',
      few: '$count результата',
      zero: '0 результатов',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeNoNew => 'Ничего нового';

  @override
  String get knowledgeFilterEmpty => 'Нет элементов в этом фильтре';

  @override
  String knowledgeOpenExternal(String host) {
    return 'Открыть внешнюю ссылку: $host';
  }

  @override
  String get knowledgeView => 'Просмотр';

  @override
  String get knowledgeRefresh => 'Обновить';

  @override
  String knowledgeCachedError(String reason, String time) {
    return 'Не удалось обновить: $reason — показана сохранённая копия от $time';
  }

  @override
  String get knowledgeJustNow => 'Только что';

  @override
  String knowledgeMinutesAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count минуты назад',
      one: '$count минуту назад',
      zero: '0 минут назад',
      many: '$count минут назад',
      few: '$count минуты назад',
    );
    return '$_temp0';
  }

  @override
  String knowledgeHoursAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count часа назад',
      one: '$count час назад',
      zero: '0 часов назад',
      many: '$count часов назад',
      few: '$count часа назад',
    );
    return '$_temp0';
  }

  @override
  String knowledgeDaysAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count дня назад',
      one: '$count день назад',
      zero: '0 дней назад',
      many: '$count дней назад',
      few: '$count дня назад',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeSortBy => 'Сортировать по';

  @override
  String get knowledgeFileType => 'Тип файла';

  @override
  String get knowledgeAddedOn => 'Добавлено';

  @override
  String get knowledgeUnavailableHere => 'Здесь недоступно';

  @override
  String get knowledgePreviewUnavailable => 'Не удалось загрузить предварительный просмотр';

  @override
  String get knowledgeProSection => 'Pro';

  @override
  String get knowledgeIdLabel => 'ID';

  @override
  String get knowledgeHashLabel => 'SHA-256';

  @override
  String get knowledgeDetailNotFound => 'Этот элемент больше не существует';

  @override
  String get knowledgeLoadMore => 'Загрузить ещё';

  @override
  String knowledgeShowingCount(int visible, int total) {
    return 'Показано $visible из $total';
  }

  @override
  String knowledgeStaleCache(String time) {
    return 'Сохранённая копия от $time может быть устаревшей';
  }

  @override
  String get homeTitle => 'Majlis — ваша команда';

  @override
  String get homeLeader => 'Лидер';

  @override
  String get homeLeaderRole => 'Ведёт команду и проверяет';

  @override
  String get homeWorkingNow => 'Работает сейчас';

  @override
  String get homeLeaderTask => 'Применяет каждый стиль и ресурс к нашей работе и превращает запасы в реальную пользу в Majlis.';

  @override
  String get homeProgressLabel => 'Прогресс задачи внедрения';

  @override
  String homeProgressGates(int percent, int passed, int total) {
    return '$percent% — проверки $passed/$total';
  }

  @override
  String get homeTeamMembers => 'Участники команды';

  @override
  String homeTeamSummary(int count) {
    return '$count агентов — у всех пронумерованные задачи';
  }

  @override
  String get homeNewTask => 'Новая задача';

  @override
  String get homeNavTeam => 'Команда';

  @override
  String get routerProMode => 'Режим Про';

  @override
  String get routerProModeOnSubtitle => 'Глубокие экраны открыты';

  @override
  String get routerProModeOffSubtitle => 'Только простая поверхность — включите для глубоких экранов';

  @override
  String get routerProTools => 'Инструменты Про';

  @override
  String get routerProToolsBody => 'Экраны глубины придут со своими частями';

  @override
  String get routerNotFound => 'Эта страница не существует';

  @override
  String get routerBackToTeam => 'Назад к команде';

  @override
  String get homeLeaderInitial => 'Л';

  @override
  String get homeStateWorking => 'Выполняет';

  @override
  String get homeStateThinking => 'Думает';

  @override
  String get homeStateWaiting => 'Ожидает';

  @override
  String get activityStubTitle => 'Пример данных';

  @override
  String get activityStubDetail => 'Тестовые данные — не настоящая активность.';

  @override
  String get homeMemberTaskReview => 'Проверка срезов Majlis перед слиянием';

  @override
  String get homeMemberTaskGuide => 'Подготовка руководства приложения и тестов';

  @override
  String get homeMemberTaskAwaitingReview => 'Ожидает проверки не исполнителем';

  @override
  String knowledgeSizeBytes(String value) {
    return '$value Б';
  }

  @override
  String knowledgeSizeKilobytes(String value) {
    return '$value КБ';
  }

  @override
  String knowledgeSizeMegabytes(String value) {
    return '$value МБ';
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
