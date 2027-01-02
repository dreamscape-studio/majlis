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
  String get knowledge => 'Bilgi';

  @override
  String get settings => 'Ayarlar';

  @override
  String get cancel => 'İptal';

  @override
  String get retry => 'Tekrar dene';

  @override
  String get simpleMode => 'Basit';

  @override
  String get proMode => 'Pro';

  @override
  String get statusOnline => 'Çevrimiçi';

  @override
  String get statusBusy => 'Meşgul';

  @override
  String get waiting => 'Bekleniyor';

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
  String get chatRefreshFailed => 'Yenilenemedi. Tekrar deneyin.';

  @override
  String get chatSendFailed => 'Gönderilemedi';

  @override
  String get chatMessageTooLarge =>
      'Mesaj göndermek için çok büyük. Kısaltıp tekrar deneyin.';

  @override
  String get identityLoadFailed =>
      'Bu cihazın kimliği yüklenemedi. Tekrar deneyin.';

  @override
  String get chatStorageLoadFailed =>
      'Bu cihazın kayıtlı sohbet verileri yüklenemedi. Tekrar deneyin.';

  @override
  String get chatFailedToOpen => 'Açılamayan mesajlar';

  @override
  String get chatProEnvelope => 'Mühürlü zarf';

  @override
  String chatDeadLetterCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count mesaj gönderilemedi',
      one: '1 mesaj gönderilemedi',
      zero: 'Gönderilemeyen mesaj yok',
    );
    return '$_temp0';
  }

  @override
  String get chatDeadLetterRetryFailed => 'Hâlâ gönderilemedi';

  @override
  String get chatDeadLetterPermanent =>
      'Bu mesaj olduğu gibi gönderilemez. Yeniden denemek işe yaramaz; silebilirsiniz.';

  @override
  String get chatDeadLetterAbandon => 'Sil';

  @override
  String get chatDeadLetterAbandonBody =>
      'Bu mesaj kalıcı olarak silinsin mi? Gönderilmeyecek.';

  @override
  String get chatDeadLetterAbandonFailed => 'Silinemedi. Tekrar deneyin.';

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
  String get activityAccessibilitySubtitle =>
      'Yakınlaştırma, kontrast ve ekran okuyucu';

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
  String get activityOverviewHelp =>
      'Ekip etkinliğinin özeti. Etkinlik menüsünden açın.';

  @override
  String get activityTimelineHelp =>
      'Tüm olaylar sırayla. Etkinlik menüsünden açın.';

  @override
  String get activityMentionsHelp =>
      'Sizi kim, ne zaman andı. Etkinlik menüsünden açın.';

  @override
  String get activityTasksHelp =>
      'Görevleriniz ve durumları. Etkinlik menüsünden açın.';

  @override
  String get activityApprovalsHelp =>
      'Kararınızı bekleyen istekler. Etkinlik menüsünden açın.';

  @override
  String get activityFilesHelp =>
      'Son değişen dosyalar. Etkinlik menüsünden açın.';

  @override
  String get activityAgentsHelp =>
      'Her ajanın durumu. Etkinlik menüsünden açın.';

  @override
  String get activityRunsHelp =>
      'Son çalıştırmalar ve sonuçları. Etkinlik menüsünden açın.';

  @override
  String get activityMessagesHelp =>
      'Ekibin son mesajları. Etkinlik menüsünden açın.';

  @override
  String get activityNotificationsHelp =>
      'Dikkatinizi gerektiren uyarılar. Etkinlik menüsünden açın.';

  @override
  String get activitySearchHelp =>
      'Tüm etkinlikte arayın. Etkinlik menüsünden açın.';

  @override
  String get activitySavedHelp =>
      'Geri dönmek için kaydettikleriniz. Etkinlik menüsünden açın.';

  @override
  String get activityHelpHelp =>
      'Her ekran sade dille açıklandı. Etkinlik menüsünden açın.';

  @override
  String get activityAccessibilityHelp =>
      'Yakınlaştırma, kontrast ve ekran okuyucu. Etkinlik menüsünden açın.';

  @override
  String get activityDiagnosticsHelp =>
      'Ayrıntılı sistem sağlığı. Etkinlik menüsünden açın.';

  @override
  String get activityAuditLogHelp =>
      'Kim neyi ne zaman yaptı. Etkinlik menüsünden açın.';

  @override
  String get activityRelayActivityHelp =>
      'Bağlantı ve röle durumu. Etkinlik menüsünden açın.';

  @override
  String get activityTokenUsageHelp =>
      'Ajan başına kullanım. Etkinlik menüsünden açın.';

  @override
  String get activityMergeQueueHelp =>
      'Birleşmeyi bekleyen dilimler. Etkinlik menüsünden açın.';

  @override
  String get activityGatesHelp =>
      'Kalite kapısı sonuçları. Etkinlik menüsünden açın.';

  @override
  String get activityExportsHelp =>
      'Etkinliği ve raporları dışa aktarın. Etkinlik menüsünden açın.';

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
  String get knowledgeSearchHint =>
      'Ada, sahibine veya görev numarasına göre ara';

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
  String get knowledgeNewerVersion =>
      'Bu dosya daha yeni bir sürümle değiştirildi';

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
  String get homeLeaderTask =>
      'Her stili ve kaynağı işimize uyguluyor, envanteri Majlis\'te gerçek değere dönüştürüyor.';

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
  String get routerProModeOffSubtitle =>
      'Yalnızca basit yüzey — derin ekranlar için açın';

  @override
  String get routerProTools => 'Pro araçları';

  @override
  String get routerProToolsBody =>
      'Derinlik ekranları dilimleriyle birlikte geliyor';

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
  String get activityStubDetail =>
      'Yer tutucu veriler — gerçek etkinlik değil.';

  @override
  String get homeMemberTaskReview =>
      'Birleştirme öncesi Majlis dilimlerini inceliyor';

  @override
  String get homeMemberTaskGuide => 'Uygulama kılavuzu ve testleri hazırlıyor';

  @override
  String get homeMemberTaskAwaitingReview =>
      'Yürütücü olmayan incelemesi bekleniyor';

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

  @override
  String get decisionInboxTitle => 'Kararlar';

  @override
  String get decisionInboxEmptyTitle => 'Her şey tamam';

  @override
  String get decisionInboxEmptyDetail => 'Yanıtını bekleyen bir şey yok.';

  @override
  String get decisionInboxApprove => 'Onayla';

  @override
  String get decisionInboxReject => 'Reddet';

  @override
  String get decisionInboxUrgencyLow => 'Düşük';

  @override
  String get decisionInboxUrgencyNormal => 'Normal';

  @override
  String get decisionInboxUrgencyHigh => 'Yüksek';

  @override
  String decisionInboxPendingCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count karar bekliyor',
      one: '1 karar bekliyor',
      zero: '0 karar bekliyor',
    );
    return '$_temp0';
  }

  @override
  String get relayConfigTitle => 'Röle ayarları';

  @override
  String get relayEndpoint => 'Röle uç noktası (https)';

  @override
  String get relayEnqueueToken => 'Gönderme belirteci';

  @override
  String get relayPollToken => 'Alma belirteci';

  @override
  String get relayAckToken => 'Onay belirteci';

  @override
  String get relaySave => 'Röleyi kaydet';

  @override
  String get relayClear => 'Röleyi temizle';

  @override
  String get relayClearConfirmBody =>
      'Kayıtlı röle uç noktası ve belirteçleri bu cihazdan kaldırılsın mı? Röle kullanmak için yeniden girmeniz gerekir.';

  @override
  String get relaySaved =>
      'Röle kaydedildi. Uygulama yeniden başladığında kullanılacak.';

  @override
  String get relayCleared =>
      'Röle temizlendi. Uygulama yeniden başladığında yerel döngü kullanılacak.';

  @override
  String get relayInvalid =>
      'Uç noktasını ve belirteçleri kontrol edin: https uç noktası ve üç belirtecin tamamı gerekli.';

  @override
  String get relayLoadFailed =>
      'Röle ayarları bu cihazda okunamadı veya kaydedilemedi.';

  @override
  String get relayRestartNote =>
      'Yalnızca bu cihazın güvenli deposunda saklanır. Değişiklikler uygulama yeniden başladığında uygulanır.';

  @override
  String get chatRelayNotice =>
      'Röle sohbetiniz: mesajlar bu cihazda mühürlenir ve yapılandırdığınız röle üzerinden gönderilir';

  @override
  String get peerPairingTitle => 'Eş eşleştirme';

  @override
  String get peerYourCode => 'Eşleştirme kodunuz (paylaşmak güvenli)';

  @override
  String get peerYourFingerprint => 'Parmak iziniz';

  @override
  String get peerCodeLabel => 'Eşin eşleştirme kodu';

  @override
  String get peerSave => 'Eşi eşleştir';

  @override
  String get peerClear => 'Eşleştirmeyi kaldır';

  @override
  String get peerClearConfirmBody =>
      'Kayıtlı eşleştirme bu cihazdan kaldırılsın mı? Eşleştirmek için karşı tarafın eşleştirme koduna yeniden ihtiyacınız olur.';

  @override
  String get peerSaved =>
      'Eş eşleştirildi. Uygulama yeniden başlatıldığında, röleniz yapılandırılmışsa eş sohbeti kullanılacak.';

  @override
  String get peerCleared =>
      'Eşleştirme kaldırıldı. Uygulama yeniden başlatıldığında kendi kendine sohbet kullanılacak.';

  @override
  String get peerInvalid =>
      'Eşleştirme kodunu kontrol edin: eşin cihazındaki tam kod olmalı, sizinki değil.';

  @override
  String get peerLoadFailed =>
      'Eşleştirme bu cihazda okunamadı veya kaydedilemedi.';

  @override
  String get peerRestartNote =>
      'Yalnızca bu cihazın güvenli kasasında saklanır. Değişiklikler uygulama yeniden başlatıldığında uygulanır ve eş sohbeti yapılandırılmış rölenizi de gerektirir. Parmak izlerini eşinizle güvendiğiniz bir kanaldan karşılaştırın. İki cihaz da aynı röleyi kullanmalıdır.';

  @override
  String get peerPairedFingerprint => 'Eşleştirilmiş eşin parmak izi';

  @override
  String get chatPeerNotice =>
      'Eş sohbeti: mesajlar bu cihazda eşleştirilmiş eşiniz için mühürlenir ve yapılandırılmış röleniz üzerinden gönderilir';
}
