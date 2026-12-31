// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for Hindi (`hi`).
class AppLocalizationsHi extends AppLocalizations {
  AppLocalizationsHi([String locale = 'hi']) : super(locale);

  @override
  String get appName => 'Majlis';

  @override
  String get home => 'होम';

  @override
  String get agents => 'एजेंट';

  @override
  String get tasks => 'कार्य';

  @override
  String get knowledge => 'ज्ञान';

  @override
  String get settings => 'सेटिंग्स';

  @override
  String get ambassador => 'राजदूत';

  @override
  String get addAgent => 'एजेंट जोड़ें';

  @override
  String get search => 'खोजें';

  @override
  String get save => 'सहेजें';

  @override
  String get cancel => 'रद्द करें';

  @override
  String get delete => 'हटाएँ';

  @override
  String get edit => 'संपादित करें';

  @override
  String get done => 'पूर्ण';

  @override
  String get back => 'पीछे';

  @override
  String get next => 'आगे';

  @override
  String get loading => 'लोड हो रहा है…';

  @override
  String get errorGeneric => 'कुछ गलत हो गया';

  @override
  String get emptyState => 'अभी यहाँ कुछ नहीं है';

  @override
  String get retry => 'पुनः प्रयास करें';

  @override
  String get signIn => 'साइन इन करें';

  @override
  String get signOut => 'साइन आउट करें';

  @override
  String get profile => 'प्रोफ़ाइल';

  @override
  String get notifications => 'सूचनाएँ';

  @override
  String get language => 'भाषा';

  @override
  String get theme => 'थीम';

  @override
  String get simpleMode => 'सरल';

  @override
  String get proMode => 'प्रो';

  @override
  String get statusOnline => 'ऑनलाइन';

  @override
  String get statusOffline => 'ऑफ़लाइन';

  @override
  String get statusBusy => 'व्यस्त';

  @override
  String get waiting => 'प्रतीक्षा';

  @override
  String get connected => 'जुड़ा हुआ';

  @override
  String get disconnected => 'डिस्कनेक्ट किया गया';

  @override
  String get confirm => 'पुष्टि करें';

  @override
  String get close => 'बंद करें';

  @override
  String get help => 'सहायता';

  @override
  String get about => 'परिचय';

  @override
  String version(String version) {
    return 'संस्करण $version';
  }

  @override
  String welcomeUser(String name) {
    return 'स्वागत है, $name';
  }

  @override
  String taskCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count कार्य',
      one: '1 कार्य',
      zero: 'कोई कार्य नहीं',
    );
    return '$_temp0';
  }

  @override
  String get chatTitle => 'चैट';

  @override
  String get chatMessages => 'संदेश';

  @override
  String get chatLoopbackNotice =>
      'स्थानीय लूपबैक चैट: संदेश स्थानीय रिले के माध्यम से इसी डिवाइस पर सील और खोले जाते हैं';

  @override
  String get chatEmpty => 'अभी कोई संदेश नहीं — पहला लिखें';

  @override
  String get chatComposeHint => 'संदेश लिखें…';

  @override
  String get chatSend => 'भेजें';

  @override
  String get chatRefresh => 'ताज़ा करें';

  @override
  String get chatSendFailed => 'भेजा नहीं जा सका';

  @override
  String get chatFailedToOpen => 'जो संदेश खोले नहीं जा सके';

  @override
  String get chatProEnvelope => 'सीलबंद लिफ़ाफ़ा';

  @override
  String get activityTitle => 'गतिविधि';

  @override
  String get activityEmpty => 'यहाँ अभी कोई गतिविधि नहीं है';

  @override
  String activityError(String error) {
    return 'एक त्रुटि हुई: $error';
  }

  @override
  String get activityOverviewTitle => 'अवलोकन';

  @override
  String get activityTimelineTitle => 'समयरेखा';

  @override
  String get activityMentionsTitle => 'उल्लेख';

  @override
  String get activityTasksTitle => 'कार्य';

  @override
  String get activityApprovalsTitle => 'अनुमोदन';

  @override
  String get activityFilesTitle => 'फ़ाइलें';

  @override
  String get activityAgentsTitle => 'एजेंट';

  @override
  String get activityRunsTitle => 'निष्पादन';

  @override
  String get activityMessagesTitle => 'संदेश';

  @override
  String get activityNotificationsTitle => 'सूचनाएँ';

  @override
  String get activitySearchTitle => 'गतिविधि खोजें';

  @override
  String get activitySavedTitle => 'सहेजे गए';

  @override
  String get activityHelpTitle => 'सहायता';

  @override
  String get activityAccessibilityTitle => 'अभिगम्यता';

  @override
  String get activityDiagnosticsTitle => 'निदान';

  @override
  String get activityAuditLogTitle => 'ऑडिट लॉग';

  @override
  String get activityRelayActivityTitle => 'रिले गतिविधि';

  @override
  String get activityTokenUsageTitle => 'टोकन उपयोग';

  @override
  String get activityMergeQueueTitle => 'मर्ज कतार';

  @override
  String get activityGatesTitle => 'गुणवत्ता द्वार';

  @override
  String get activityExportsTitle => 'निर्यात';

  @override
  String get activityOverviewSubtitle => 'टीम गतिविधि का सारांश';

  @override
  String get activityTimelineSubtitle => 'सभी घटनाएँ क्रम में';

  @override
  String get activityMentionsSubtitle => 'किसने आपको कब उल्लेख किया';

  @override
  String get activityTasksSubtitle => 'आपके कार्य और उनकी स्थिति';

  @override
  String get activityApprovalsSubtitle => 'आपके निर्णय की प्रतीक्षा करते अनुरोध';

  @override
  String get activityFilesSubtitle => 'हाल में बदली फ़ाइलें';

  @override
  String get activityAgentsSubtitle => 'प्रत्येक एजेंट की स्थिति';

  @override
  String get activityRunsSubtitle => 'हाल के रन और उनके परिणाम';

  @override
  String get activityMessagesSubtitle => 'टीम के नवीनतम संदेश';

  @override
  String get activityNotificationsSubtitle => 'आपका ध्यान चाहने वाले अलर्ट';

  @override
  String get activitySearchSubtitle => 'सभी गतिविधि में खोजें';

  @override
  String get activitySavedSubtitle => 'वापस देखने के लिए सहेजी गई वस्तुएँ';

  @override
  String get activityHelpSubtitle => 'हर स्क्रीन सरल भाषा में समझाई गई';

  @override
  String get activityAccessibilitySubtitle => 'ज़ूम, कंट्रास्ट और स्क्रीन रीडर';

  @override
  String get activityDiagnosticsSubtitle => 'सिस्टम की विस्तृत स्थिति';

  @override
  String get activityAuditLogSubtitle => 'किसने क्या और कब किया';

  @override
  String get activityRelayActivitySubtitle => 'कनेक्शन और रिले की स्थिति';

  @override
  String get activityTokenUsageSubtitle => 'प्रत्येक एजेंट का उपयोग';

  @override
  String get activityMergeQueueSubtitle => 'मर्ज की प्रतीक्षा करते स्लाइस';

  @override
  String get activityGatesSubtitle => 'गुणवत्ता गेट के परिणाम';

  @override
  String get activityExportsSubtitle => 'गतिविधि और रिपोर्ट निर्यात करें';

  @override
  String get activityOverviewHelp => 'टीम गतिविधि का सारांश। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityTimelineHelp => 'सभी घटनाएँ क्रम में। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityMentionsHelp => 'किसने आपको कब उल्लेख किया। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityTasksHelp => 'आपके कार्य और उनकी स्थिति। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityApprovalsHelp => 'आपके निर्णय की प्रतीक्षा करते अनुरोध। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityFilesHelp => 'हाल में बदली फ़ाइलें। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityAgentsHelp => 'प्रत्येक एजेंट की स्थिति। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityRunsHelp => 'हाल के रन और उनके परिणाम। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityMessagesHelp => 'टीम के नवीनतम संदेश। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityNotificationsHelp => 'आपका ध्यान चाहने वाले अलर्ट। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activitySearchHelp => 'सभी गतिविधि में खोजें। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activitySavedHelp => 'वापस देखने के लिए सहेजी गई वस्तुएँ। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityHelpHelp => 'हर स्क्रीन सरल भाषा में समझाई गई। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityAccessibilityHelp => 'ज़ूम, कंट्रास्ट और स्क्रीन रीडर। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityDiagnosticsHelp => 'सिस्टम की विस्तृत स्थिति। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityAuditLogHelp => 'किसने क्या और कब किया। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityRelayActivityHelp => 'कनेक्शन और रिले की स्थिति। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityTokenUsageHelp => 'प्रत्येक एजेंट का उपयोग। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityMergeQueueHelp => 'मर्ज की प्रतीक्षा करते स्लाइस। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityGatesHelp => 'गुणवत्ता गेट के परिणाम। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityExportsHelp => 'गतिविधि और रिपोर्ट निर्यात करें। इसे गतिविधि मेनू से खोलें।';

  @override
  String activityScreenPosition(int index, int total) {
    return 'स्क्रीन $index, कुल $total में से';
  }

  @override
  String get activitySimpleModeSemantics => 'सरल मोड';

  @override
  String get activityProModeSemantics => 'प्रो मोड';

  @override
  String get knowledgeTitle => 'ज्ञान और फ़ाइलें';

  @override
  String get knowledgeSearchHint => 'नाम, स्वामी या कार्य संख्या से खोजें';

  @override
  String get knowledgeEmpty => 'अभी कोई फ़ाइल नहीं';

  @override
  String knowledgeNoResults(String query) {
    return '«$query» के लिए कोई परिणाम नहीं';
  }

  @override
  String get knowledgeClearSearch => 'खोज साफ़ करें';

  @override
  String get knowledgeLoading => 'ज्ञान लोड हो रहा है…';

  @override
  String knowledgeOffline(String time) {
    return 'ऑफ़लाइन — $time की अंतिम सहेजी प्रति';
  }

  @override
  String knowledgeUpdated(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'अपडेट हुआ, $count आइटम',
      one: 'अपडेट हुआ, 1 आइटम',
      zero: 'अपडेट हुआ, 0 आइटम',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeReplaced => 'बदला गया';

  @override
  String get knowledgeNew => 'नया';

  @override
  String knowledgeUploading(int percent) {
    return 'अपलोड हो रहा है $percent%';
  }

  @override
  String get knowledgeUploadFailed => 'अपलोड विफल';

  @override
  String get knowledgeDownload => 'डाउनलोड करें';

  @override
  String get knowledgeCopyName => 'नाम कॉपी करें';

  @override
  String get knowledgeCopyId => 'ID कॉपी करें';

  @override
  String get knowledgeCopied => 'कॉपी हो गया';

  @override
  String get knowledgeNewerVersion => 'यह फ़ाइल नए संस्करण से बदल दी गई है';

  @override
  String get knowledgeReload => 'फिर से लोड करें';

  @override
  String knowledgeUsage(String used, String total) {
    return '$total में से $used';
  }

  @override
  String get knowledgeFilterAll => 'सभी';

  @override
  String get knowledgeFilterMine => 'मेरी फ़ाइलें';

  @override
  String get knowledgeFilterStatus => 'स्थिति फ़ाइलें';

  @override
  String get knowledgeFilterDeliveries => 'डिलीवरी';

  @override
  String get knowledgeFilterImages => 'छवियाँ';

  @override
  String get knowledgeFilterLinksNotes => 'लिंक और नोट्स';

  @override
  String get knowledgeSortNewest => 'हाल में बदली गईं';

  @override
  String get knowledgeSortName => 'नाम A–Z';

  @override
  String get knowledgeSortLargest => 'सबसे बड़ी पहले';

  @override
  String get knowledgeSortOldest => 'सबसे पुरानी पहले';

  @override
  String get knowledgeShowAll => 'सभी दिखाएँ';

  @override
  String get knowledgeUpdatesAvailable => 'अपडेट उपलब्ध हैं';

  @override
  String get knowledgeNoPermission => 'इस आइटम को खोलने की अनुमति नहीं';

  @override
  String get knowledgeCancelUpload => 'अपलोड रद्द करें';

  @override
  String get knowledgeRemoveLocal => 'स्थानीय सूची से हटाएँ';

  @override
  String get knowledgeTooLargeToPreview => 'यहाँ पूर्वावलोकन के लिए बहुत बड़ी';

  @override
  String knowledgeSearchResultsCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count परिणाम',
      one: '1 परिणाम',
      zero: '0 परिणाम',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeNoNew => 'कुछ नया नहीं';

  @override
  String get knowledgeFilterEmpty => 'इस फ़िल्टर में कोई आइटम नहीं';

  @override
  String knowledgeOpenExternal(String host) {
    return 'बाहरी लिंक खोलें: $host';
  }

  @override
  String get knowledgeView => 'देखें';

  @override
  String get knowledgeRefresh => 'रीफ़्रेश करें';

  @override
  String knowledgeCachedError(String reason, String time) {
    return 'रीफ़्रेश नहीं हो सका: $reason — $time की सहेजी प्रति दिखाई जा रही है';
  }

  @override
  String get knowledgeJustNow => 'अभी-अभी';

  @override
  String knowledgeMinutesAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count मिनट पहले',
      one: '1 मिनट पहले',
      zero: '0 मिनट पहले',
    );
    return '$_temp0';
  }

  @override
  String knowledgeHoursAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count घंटे पहले',
      one: '1 घंटे पहले',
      zero: '0 घंटे पहले',
    );
    return '$_temp0';
  }

  @override
  String knowledgeDaysAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count दिन पहले',
      one: '1 दिन पहले',
      zero: '0 दिन पहले',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeSortBy => 'क्रमबद्ध करें';

  @override
  String get knowledgeFileType => 'फ़ाइल का प्रकार';

  @override
  String get knowledgeAddedOn => 'जोड़ा गया';

  @override
  String get knowledgeUnavailableHere => 'यहाँ उपलब्ध नहीं है';

  @override
  String get knowledgePreviewUnavailable => 'पूर्वावलोकन लोड नहीं हो सका';

  @override
  String get knowledgeProSection => 'Pro';

  @override
  String get knowledgeIdLabel => 'ID';

  @override
  String get knowledgeHashLabel => 'SHA-256';

  @override
  String get knowledgeDetailNotFound => 'यह आइटम अब मौजूद नहीं है';

  @override
  String get knowledgeLoadMore => 'और लोड करें';

  @override
  String knowledgeShowingCount(int visible, int total) {
    return '$total में से $visible दिखाए जा रहे हैं';
  }

  @override
  String knowledgeStaleCache(String time) {
    return '$time की सहेजी प्रति पुरानी हो सकती है';
  }

  @override
  String get homeTitle => 'Majlis — आपकी टीम';

  @override
  String get homeLeader => 'नेता';

  @override
  String get homeLeaderRole => 'टीम का नेतृत्व और समीक्षा करता है';

  @override
  String get homeWorkingNow => 'अभी कार्यरत';

  @override
  String get homeLeaderTask => 'हर शैली और संसाधन को हमारे काम पर लागू कर रहा है और भंडार को Majlis में वास्तविक मूल्य में बदल रहा है।';

  @override
  String get homeProgressLabel => 'कार्यान्वयन कार्य की प्रगति';

  @override
  String homeProgressGates(int percent, int passed, int total) {
    return '$percent% — जाँचें $passed/$total';
  }

  @override
  String get homeTeamMembers => 'टीम के सदस्य';

  @override
  String homeTeamSummary(int count) {
    return '$count एजेंट — सभी के पास क्रमांकित कार्य हैं';
  }

  @override
  String get homeNewTask => 'नया कार्य';

  @override
  String get homeNavTeam => 'टीम';

  @override
  String get routerProMode => 'प्रो मोड';

  @override
  String get routerProModeOnSubtitle => 'गहरी स्क्रीन खुली हैं';

  @override
  String get routerProModeOffSubtitle => 'केवल सरल सतह — गहरी स्क्रीन के लिए इसे चालू करें';

  @override
  String get routerProTools => 'प्रो टूल';

  @override
  String get routerProToolsBody => 'गहराई वाली स्क्रीन अपने हिस्सों के साथ आएँगी';

  @override
  String get routerNotFound => 'यह पेज मौजूद नहीं है';

  @override
  String get routerBackToTeam => 'टीम पर वापस जाएँ';

  @override
  String get homeLeaderInitial => 'न';

  @override
  String get homeStateWorking => 'कार्यरत';

  @override
  String get homeStateThinking => 'सोच रहा';

  @override
  String get homeStateWaiting => 'प्रतीक्षारत';

  @override
  String get activityStubTitle => 'नमूना डेटा';

  @override
  String get activityStubDetail => 'परीक्षण डेटा — वास्तविक गतिविधि नहीं है।';

  @override
  String get homeMemberTaskReview => 'मर्ज से पहले Majlis स्लाइस की समीक्षा';

  @override
  String get homeMemberTaskGuide => 'ऐप गाइड और परीक्षण तैयार कर रहा है';

  @override
  String get homeMemberTaskAwaitingReview => 'गैर-निष्पादक समीक्षा की प्रतीक्षा';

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
