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

  @override
  String get activityOverviewSubtitle => 'Ekip etkinliğinin özeti';

  @override
  String get activityTimelineSubtitle => 'Tüm olaylar sırayla';

  @override
  String get activityMentionsSubtitle => 'Sizi kim, ne zaman andı';

  @override
  String get activityTasksSubtitle => 'Görevleriniz ve durumları';

  @override
  String get activityApprovalsSubtitle => 'Kararınızı bekleyen istekler';

  @override
  String get activityFilesSubtitle => 'Son değişen dosyalar';

  @override
  String get activityAgentsSubtitle => 'Her ajanın durumu';

  @override
  String get activityRunsSubtitle => 'Son çalıştırmalar ve sonuçları';

  @override
  String get activityMessagesSubtitle => 'Ekibin son mesajları';

  @override
  String get activityNotificationsSubtitle => 'Dikkatinizi gerektiren uyarılar';

  @override
  String get activitySearchSubtitle => 'Tüm etkinlikte arayın';

  @override
  String get activitySavedSubtitle => 'Geri dönmek için kaydettikleriniz';

  @override
  String get activityHelpSubtitle => 'Her ekran sade dille açıklandı';

  @override
  String get activityAccessibilitySubtitle => 'Yakınlaştırma, kontrast ve ekran okuyucu';

  @override
  String get activityDiagnosticsSubtitle => 'Ayrıntılı sistem sağlığı';

  @override
  String get activityAuditLogSubtitle => 'Kim neyi ne zaman yaptı';

  @override
  String get activityRelayActivitySubtitle => 'Bağlantı ve röle durumu';

  @override
  String get activityTokenUsageSubtitle => 'Ajan başına kullanım';

  @override
  String get activityMergeQueueSubtitle => 'Birleşmeyi bekleyen dilimler';

  @override
  String get activityGatesSubtitle => 'Kalite kapısı sonuçları';

  @override
  String get activityExportsSubtitle => 'Etkinliği ve raporları dışa aktarın';

  @override
  String get activityOverviewHelp => 'Ekip etkinliğinin özeti. Etkinlik menüsünden açın.';

  @override
  String get activityTimelineHelp => 'Tüm olaylar sırayla. Etkinlik menüsünden açın.';

  @override
  String get activityMentionsHelp => 'Sizi kim, ne zaman andı. Etkinlik menüsünden açın.';

  @override
  String get activityTasksHelp => 'Görevleriniz ve durumları. Etkinlik menüsünden açın.';

  @override
  String get activityApprovalsHelp => 'Kararınızı bekleyen istekler. Etkinlik menüsünden açın.';

  @override
  String get activityFilesHelp => 'Son değişen dosyalar. Etkinlik menüsünden açın.';

  @override
  String get activityAgentsHelp => 'Her ajanın durumu. Etkinlik menüsünden açın.';

  @override
  String get activityRunsHelp => 'Son çalıştırmalar ve sonuçları. Etkinlik menüsünden açın.';

  @override
  String get activityMessagesHelp => 'Ekibin son mesajları. Etkinlik menüsünden açın.';

  @override
  String get activityNotificationsHelp => 'Dikkatinizi gerektiren uyarılar. Etkinlik menüsünden açın.';

  @override
  String get activitySearchHelp => 'Tüm etkinlikte arayın. Etkinlik menüsünden açın.';

  @override
  String get activitySavedHelp => 'Geri dönmek için kaydettikleriniz. Etkinlik menüsünden açın.';

  @override
  String get activityHelpHelp => 'Her ekran sade dille açıklandı. Etkinlik menüsünden açın.';

  @override
  String get activityAccessibilityHelp => 'Yakınlaştırma, kontrast ve ekran okuyucu. Etkinlik menüsünden açın.';

  @override
  String get activityDiagnosticsHelp => 'Ayrıntılı sistem sağlığı. Etkinlik menüsünden açın.';

  @override
  String get activityAuditLogHelp => 'Kim neyi ne zaman yaptı. Etkinlik menüsünden açın.';

  @override
  String get activityRelayActivityHelp => 'Bağlantı ve röle durumu. Etkinlik menüsünden açın.';

  @override
  String get activityTokenUsageHelp => 'Ajan başına kullanım. Etkinlik menüsünden açın.';

  @override
  String get activityMergeQueueHelp => 'Birleşmeyi bekleyen dilimler. Etkinlik menüsünden açın.';

  @override
  String get activityGatesHelp => 'Kalite kapısı sonuçları. Etkinlik menüsünden açın.';

  @override
  String get activityExportsHelp => 'Etkinliği ve raporları dışa aktarın. Etkinlik menüsünden açın.';

  @override
  String activityScreenPosition(int index, int total) {
    return 'Ekran $index, toplam $total';
  }

  @override
  String get activitySimpleModeSemantics => 'Basit mod';

  @override
  String get activityProModeSemantics => 'Pro modu';

  @override
  String get knowledgeTitle => 'Bilgi ve dosyalar';

  @override
  String get knowledgeSearchHint => 'Ada, sahibine veya görev numarasına göre ara';

  @override
  String get knowledgeEmpty => 'Henüz dosya yok';

  @override
  String knowledgeNoResults(String query) {
    return '«$query» için sonuç yok';
  }

  @override
  String get knowledgeClearSearch => 'Aramayı temizle';

  @override
  String get knowledgeLoading => 'Bilgi yükleniyor…';

  @override
  String knowledgeOffline(String time) {
    return 'Çevrimdışı — son kaydedilen kopya: $time';
  }

  @override
  String knowledgeUpdated(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Güncellendi, $count öğe',
      one: 'Güncellendi, 1 öğe',
      zero: 'Güncellendi, 0 öğe',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeReplaced => 'Değiştirildi';

  @override
  String get knowledgeNew => 'Yeni';

  @override
  String knowledgeUploading(int percent) {
    return 'Yükleniyor %$percent';
  }

  @override
  String get knowledgeUploadFailed => 'Yükleme başarısız';

  @override
  String get knowledgeDownload => 'İndir';

  @override
  String get knowledgeCopyName => 'Adı kopyala';

  @override
  String get knowledgeCopyId => 'Kimliği kopyala';

  @override
  String get knowledgeCopied => 'Kopyalandı';

  @override
  String get knowledgeNewerVersion => 'Bu dosya daha yeni bir sürümle değiştirildi';

  @override
  String get knowledgeReload => 'Yeniden yükle';

  @override
  String knowledgeUsage(String used, String total) {
    return '$used / $total';
  }

  @override
  String get knowledgeFilterAll => 'Tümü';

  @override
  String get knowledgeFilterMine => 'Dosyalarım';

  @override
  String get knowledgeFilterStatus => 'Durum dosyaları';

  @override
  String get knowledgeFilterDeliveries => 'Teslimatlar';

  @override
  String get knowledgeFilterImages => 'Görseller';

  @override
  String get knowledgeFilterLinksNotes => 'Bağlantılar ve notlar';

  @override
  String get knowledgeSortNewest => 'Son değiştirilenler';

  @override
  String get knowledgeSortName => 'Ad A–Z';

  @override
  String get knowledgeSortLargest => 'Önce en büyük';

  @override
  String get knowledgeSortOldest => 'Önce en eski';

  @override
  String get knowledgeShowAll => 'Tümünü göster';

  @override
  String get knowledgeUpdatesAvailable => 'Güncellemeler mevcut';

  @override
  String get knowledgeNoPermission => 'Bu öğeyi açma izniniz yok';

  @override
  String get knowledgeCancelUpload => 'Yüklemeyi iptal et';

  @override
  String get knowledgeRemoveLocal => 'Yerel listeden kaldır';

  @override
  String get knowledgeTooLargeToPreview => 'Burada önizleme için çok büyük';

  @override
  String knowledgeSearchResultsCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count sonuç',
      one: '1 sonuç',
      zero: '0 sonuç',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeNoNew => 'Yeni bir şey yok';

  @override
  String get knowledgeFilterEmpty => 'Bu filtrede öğe yok';

  @override
  String knowledgeOpenExternal(String host) {
    return 'Dış bağlantıyı aç: $host';
  }

  @override
  String get knowledgeView => 'Görüntüle';

  @override
  String get knowledgeRefresh => 'Yenile';

  @override
  String knowledgeCachedError(String reason, String time) {
    return 'Yenilenemedi: $reason — $time tarihli kayıtlı kopya gösteriliyor';
  }

  @override
  String get knowledgeJustNow => 'Az önce';

  @override
  String knowledgeMinutesAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count dakika önce',
      one: '1 dakika önce',
      zero: '0 dakika önce',
    );
    return '$_temp0';
  }

  @override
  String knowledgeHoursAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count saat önce',
      one: '1 saat önce',
      zero: '0 saat önce',
    );
    return '$_temp0';
  }

  @override
  String knowledgeDaysAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count gün önce',
      one: '1 gün önce',
      zero: '0 gün önce',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeSortBy => 'Sıralama ölçütü';

  @override
  String get knowledgeFileType => 'Dosya türü';

  @override
  String get knowledgeAddedOn => 'Eklenme tarihi';

  @override
  String get knowledgeUnavailableHere => 'Burada kullanılamıyor';

  @override
  String get knowledgePreviewUnavailable => 'Önizleme yüklenemedi';

  @override
  String get knowledgeProSection => 'Pro';

  @override
  String get knowledgeIdLabel => 'ID';

  @override
  String get knowledgeHashLabel => 'SHA-256';

  @override
  String get knowledgeDetailNotFound => 'Bu öğe artık yok';

  @override
  String get knowledgeLoadMore => 'Daha fazla yükle';

  @override
  String knowledgeShowingCount(int visible, int total) {
    return '$total öğeden $visible tanesi gösteriliyor';
  }

  @override
  String knowledgeStaleCache(String time) {
    return '$time tarihli kayıtlı kopya güncel olmayabilir';
  }

  @override
  String get homeTitle => 'Majlis — ekibiniz';

  @override
  String get homeLeader => 'Lider';

  @override
  String get homeLeaderRole => 'Ekibi yönetir ve inceler';

  @override
  String get homeWorkingNow => 'Şu an çalışıyor';

  @override
  String get homeLeaderTask => 'Her stili ve kaynağı işimize uyguluyor, envanteri Majlis\'te gerçek değere dönüştürüyor.';

  @override
  String get homeProgressLabel => 'Uygulama görevinin ilerlemesi';

  @override
  String homeProgressGates(int percent, int passed, int total) {
    return '%$percent — kontroller $passed/$total';
  }

  @override
  String get homeTeamMembers => 'Ekip üyeleri';

  @override
  String homeTeamSummary(int count) {
    return '$count ajan — hepsinin numaralı görevleri var';
  }

  @override
  String get homeNewTask => 'Yeni görev';

  @override
  String get homeNavTeam => 'Ekip';

  @override
  String get routerProMode => 'Pro modu';

  @override
  String get routerProModeOnSubtitle => 'Derin ekranlar açık';

  @override
  String get routerProModeOffSubtitle => 'Yalnızca basit yüzey — derin ekranlar için açın';

  @override
  String get routerProTools => 'Pro araçları';

  @override
  String get routerProToolsBody => 'Derinlik ekranları dilimleriyle birlikte geliyor';

  @override
  String get routerNotFound => 'Bu sayfa yok';

  @override
  String get routerBackToTeam => 'Ekibe geri dön';

  @override
  String get homeLeaderInitial => 'L';

  @override
  String get homeStateWorking => 'Yürütüyor';

  @override
  String get homeStateThinking => 'Düşünüyor';

  @override
  String get homeStateWaiting => 'Bekliyor';

  @override
  String get activityStubTitle => 'Örnek veriler';

  @override
  String get activityStubDetail => 'Yer tutucu veriler — gerçek etkinlik değil.';

  @override
  String get homeMemberTaskReview => 'Birleştirme öncesi Majlis dilimlerini inceliyor';

  @override
  String get homeMemberTaskGuide => 'Uygulama kılavuzu ve testleri hazırlıyor';

  @override
  String get homeMemberTaskAwaitingReview => 'Yürütücü olmayan incelemesi bekleniyor';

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
    return '%$percent';
  }

}
