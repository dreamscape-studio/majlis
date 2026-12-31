// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for Turkish (`tr`).
class AppLocalizationsTr extends AppLocalizations {
  AppLocalizationsTr([String locale = 'tr']) : super(locale);

  @override
  String get appName => 'Majlis';

  @override
  String get home => 'Ana sayfa';

  @override
  String get agents => 'Ajanlar';

  @override
  String get tasks => 'Görevler';

  @override
  String get knowledge => 'Bilgi';

  @override
  String get settings => 'Ayarlar';

  @override
  String get ambassador => 'Büyükelçi';

  @override
  String get addAgent => 'Ajan ekle';

  @override
  String get search => 'Ara';

  @override
  String get save => 'Kaydet';

  @override
  String get cancel => 'İptal';

  @override
  String get delete => 'Sil';

  @override
  String get edit => 'Düzenle';

  @override
  String get done => 'Bitti';

  @override
  String get back => 'Geri';

  @override
  String get next => 'İleri';

  @override
  String get loading => 'Yükleniyor…';

  @override
  String get errorGeneric => 'Bir şeyler ters gitti';

  @override
  String get emptyState => 'Burada henüz bir şey yok';

  @override
  String get retry => 'Tekrar dene';

  @override
  String get signIn => 'Giriş yap';

  @override
  String get signOut => 'Çıkış yap';

  @override
  String get profile => 'Profil';

  @override
  String get notifications => 'Bildirimler';

  @override
  String get language => 'Dil';

  @override
  String get theme => 'Tema';

  @override
  String get simpleMode => 'Basit';

  @override
  String get proMode => 'Pro';

  @override
  String get statusOnline => 'Çevrimiçi';

  @override
  String get statusOffline => 'Çevrimdışı';

  @override
  String get statusBusy => 'Meşgul';

  @override
  String get waiting => 'Bekleniyor';

  @override
  String get connected => 'Bağlı';

  @override
  String get disconnected => 'Bağlantı kesildi';

  @override
  String get confirm => 'Onayla';

  @override
  String get close => 'Kapat';

  @override
  String get help => 'Yardım';

  @override
  String get about => 'Hakkında';

  @override
  String version(String version) {
    return 'Sürüm $version';
  }

  @override
  String welcomeUser(String name) {
    return 'Hoş geldiniz, $name';
  }

  @override
  String taskCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count görev',
      one: '1 görev',
      zero: 'Görev yok',
    );
    return '$_temp0';
  }

  @override
  String get chatTitle => 'Sohbet';

  @override
  String get chatMessages => 'Mesajlar';

  @override
  String get chatLoopbackNotice =>
      'Yerel geri döngü sohbeti: mesajlar yerel aktarıcı üzerinden bu cihazda mühürlenir ve açılır';

  @override
  String get chatEmpty => 'Henüz mesaj yok — ilkini yazın';

  @override
  String get chatComposeHint => 'Mesaj yazın…';

  @override
  String get chatSend => 'Gönder';

  @override
  String get chatRefresh => 'Yenile';

  @override
  String get chatSendFailed => 'Gönderilemedi';

  @override
  String get chatFailedToOpen => 'Açılamayan mesajlar';

  @override
  String get chatProEnvelope => 'Mühürlü zarf';

  @override
  String get activityTitle => 'Etkinlik';

  @override
  String get activityEmpty => 'Burada henüz etkinlik yok';

  @override
  String activityError(String error) {
    return 'Bir hata oluştu: $error';
  }

  @override
  String get activityOverviewTitle => 'Genel bakış';

  @override
  String get activityTimelineTitle => 'Zaman çizelgesi';

  @override
  String get activityMentionsTitle => 'Bahsedilmeler';

  @override
  String get activityTasksTitle => 'Görevler';

  @override
  String get activityApprovalsTitle => 'Onaylar';

  @override
  String get activityFilesTitle => 'Dosyalar';

  @override
  String get activityAgentsTitle => 'Ajanlar';

  @override
  String get activityRunsTitle => 'Çalıştırmalar';

  @override
  String get activityMessagesTitle => 'Mesajlar';

  @override
  String get activityNotificationsTitle => 'Bildirimler';

  @override
  String get activitySearchTitle => 'Etkinlikte ara';

  @override
  String get activitySavedTitle => 'Kaydedilenler';

  @override
  String get activityHelpTitle => 'Yardım';

  @override
  String get activityAccessibilityTitle => 'Erişilebilirlik';

  @override
  String get activityDiagnosticsTitle => 'Tanılama';

  @override
  String get activityAuditLogTitle => 'Denetim günlüğü';

  @override
  String get activityRelayActivityTitle => 'Aktarıcı etkinliği';

  @override
  String get activityTokenUsageTitle => 'Token kullanımı';

  @override
  String get activityMergeQueueTitle => 'Birleştirme kuyruğu';

  @override
  String get activityGatesTitle => 'Kalite kapıları';

  @override
  String get activityExportsTitle => 'Dışa aktarımlar';
}
