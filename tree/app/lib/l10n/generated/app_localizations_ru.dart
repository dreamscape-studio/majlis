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
}
