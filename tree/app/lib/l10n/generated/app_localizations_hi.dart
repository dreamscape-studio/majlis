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
  String get knowledge => 'ज्ञान';

  @override
  String get settings => 'सेटिंग्स';

  @override
  String get cancel => 'रद्द करें';

  @override
  String get retry => 'पुनः प्रयास करें';

  @override
  String get simpleMode => 'सरल';

  @override
  String get proMode => 'प्रो';

  @override
  String get statusOnline => 'ऑनलाइन';

  @override
  String get statusBusy => 'व्यस्त';

  @override
  String get waiting => 'प्रतीक्षा';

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
  String get chatRefreshFailed => 'रिफ़्रेश नहीं हो सका। फिर से कोशिश करें।';

  @override
  String get chatSendFailed => 'भेजा नहीं जा सका';

  @override
  String get chatMessageTooLarge =>
      'संदेश भेजने के लिए बहुत बड़ा है। इसे छोटा करके फिर कोशिश करें।';

  @override
  String get identityLoadFailed =>
      'इस डिवाइस की पहचान लोड नहीं हो सकी। फिर से प्रयास करें।';

  @override
  String get chatStorageLoadFailed =>
      'इस डिवाइस का सहेजा गया चैट डेटा लोड नहीं हो सका। फिर से कोशिश करें।';

  @override
  String get chatFailedToOpen => 'जो संदेश खोले नहीं जा सके';

  @override
  String get chatProEnvelope => 'सीलबंद लिफ़ाफ़ा';

  @override
  String chatDeadLetterCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count संदेश नहीं भेजे जा सके',
      one: '1 संदेश नहीं भेजा जा सका',
      zero: 'कोई संदेश नहीं भेजा जा सका',
    );
    return '$_temp0';
  }

  @override
  String get chatDeadLetterRetryFailed => 'फिर भी नहीं भेजा जा सका';

  @override
  String get chatDeadLetterPermanent =>
      'यह संदेश इस रूप में नहीं भेजा जा सकता। फिर कोशिश करने से मदद नहीं मिलेगी; आप इसे हटा सकते हैं।';

  @override
  String get chatDeadLetterAbandon => 'हटाएं';

  @override
  String get chatDeadLetterAbandonBody =>
      'क्या इस संदेश को हमेशा के लिए हटा दें? यह नहीं भेजा जाएगा।';

  @override
  String get chatDeadLetterAbandonFailed =>
      'हटाया नहीं जा सका। फिर कोशिश करें।';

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
  String get activityApprovalsSubtitle =>
      'आपके निर्णय की प्रतीक्षा करते अनुरोध';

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
  String get activityOverviewHelp =>
      'टीम गतिविधि का सारांश। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityTimelineHelp =>
      'सभी घटनाएँ क्रम में। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityMentionsHelp =>
      'किसने आपको कब उल्लेख किया। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityTasksHelp =>
      'आपके कार्य और उनकी स्थिति। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityApprovalsHelp =>
      'आपके निर्णय की प्रतीक्षा करते अनुरोध। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityFilesHelp =>
      'हाल में बदली फ़ाइलें। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityAgentsHelp =>
      'प्रत्येक एजेंट की स्थिति। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityRunsHelp =>
      'हाल के रन और उनके परिणाम। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityMessagesHelp =>
      'टीम के नवीनतम संदेश। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityNotificationsHelp =>
      'आपका ध्यान चाहने वाले अलर्ट। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activitySearchHelp =>
      'सभी गतिविधि में खोजें। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activitySavedHelp =>
      'वापस देखने के लिए सहेजी गई वस्तुएँ। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityHelpHelp =>
      'हर स्क्रीन सरल भाषा में समझाई गई। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityAccessibilityHelp =>
      'ज़ूम, कंट्रास्ट और स्क्रीन रीडर। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityDiagnosticsHelp =>
      'सिस्टम की विस्तृत स्थिति। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityAuditLogHelp =>
      'किसने क्या और कब किया। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityRelayActivityHelp =>
      'कनेक्शन और रिले की स्थिति। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityTokenUsageHelp =>
      'प्रत्येक एजेंट का उपयोग। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityMergeQueueHelp =>
      'मर्ज की प्रतीक्षा करते स्लाइस। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityGatesHelp =>
      'गुणवत्ता गेट के परिणाम। इसे गतिविधि मेनू से खोलें।';

  @override
  String get activityExportsHelp =>
      'गतिविधि और रिपोर्ट निर्यात करें। इसे गतिविधि मेनू से खोलें।';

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
  String get homeLeaderTask =>
      'हर शैली और संसाधन को हमारे काम पर लागू कर रहा है और भंडार को Majlis में वास्तविक मूल्य में बदल रहा है।';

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
  String get routerProModeOffSubtitle =>
      'केवल सरल सतह — गहरी स्क्रीन के लिए इसे चालू करें';

  @override
  String get routerProTools => 'प्रो टूल';

  @override
  String get routerProToolsBody =>
      'गहराई वाली स्क्रीन अपने हिस्सों के साथ आएँगी';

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
  String get homeMemberTaskAwaitingReview =>
      'गैर-निष्पादक समीक्षा की प्रतीक्षा';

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
  String get decisionInboxTitle => 'निर्णय';

  @override
  String get decisionInboxEmptyTitle => 'सब पूरा';

  @override
  String get decisionInboxEmptyDetail =>
      'कुछ भी आपके जवाब की प्रतीक्षा नहीं कर रहा।';

  @override
  String get decisionInboxApprove => 'स्वीकृत करें';

  @override
  String get decisionInboxReject => 'अस्वीकार करें';

  @override
  String get decisionInboxUrgencyLow => 'कम';

  @override
  String get decisionInboxUrgencyNormal => 'सामान्य';

  @override
  String get decisionInboxUrgencyHigh => 'अधिक';

  @override
  String decisionInboxPendingCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count निर्णय की प्रतीक्षा में',
      one: '1 निर्णय की प्रतीक्षा में',
      zero: '0 निर्णय की प्रतीक्षा में',
    );
    return '$_temp0';
  }

  @override
  String get relayConfigTitle => 'रिले सेटिंग';

  @override
  String get relayEndpoint => 'रिले एंडपॉइंट (https)';

  @override
  String get relayEnqueueToken => 'भेजने का टोकन';

  @override
  String get relayPollToken => 'प्राप्ति टोकन';

  @override
  String get relayAckToken => 'पुष्टि टोकन';

  @override
  String get relaySave => 'रिले सहेजें';

  @override
  String get relayClear => 'रिले साफ़ करें';

  @override
  String get relayClearConfirmBody =>
      'इस डिवाइस से सहेजा गया रिले एंडपॉइंट और टोकन हटाएँ? रिले उपयोग करने के लिए आपको उन्हें फिर से दर्ज करना होगा।';

  @override
  String get relaySaved =>
      'रिले सहेजा गया। ऐप फिर शुरू होने पर इसका उपयोग होगा।';

  @override
  String get relayCleared =>
      'रिले साफ़ किया गया। ऐप फिर शुरू होने पर स्थानीय लूपबैक उपयोग होगा।';

  @override
  String get relayInvalid =>
      'एंडपॉइंट और टोकन जाँचें: https एंडपॉइंट और तीनों टोकन आवश्यक हैं।';

  @override
  String get relayLoadFailed =>
      'इस डिवाइस पर रिले सेटिंग पढ़ी या सहेजी नहीं जा सकी।';

  @override
  String get relayRestartNote =>
      'केवल इस डिवाइस के सुरक्षित स्टोर में रखा जाता है। बदलाव ऐप फिर शुरू होने पर लागू होते हैं।';

  @override
  String get chatRelayNotice =>
      'आपकी रिले चैट: संदेश इस डिवाइस पर सील होकर आपके कॉन्फ़िगर किए रिले से भेजे जाते हैं';

  @override
  String get peerPairingTitle => 'साथी जोड़ना';

  @override
  String get peerYourCode => 'आपका जोड़ने का कोड (साझा करना सुरक्षित है)';

  @override
  String get peerYourFingerprint => 'आपका फ़िंगरप्रिंट';

  @override
  String get peerCodeLabel => 'साथी का जोड़ने का कोड';

  @override
  String get peerSave => 'साथी जोड़ें';

  @override
  String get peerClear => 'जोड़ हटाएँ';

  @override
  String get peerClearConfirmBody =>
      'इस डिवाइस से सहेजी गई पेयरिंग हटाएँ? पेयर करने के लिए आपको दूसरे डिवाइस का पेयरिंग कोड फिर से चाहिए होगा।';

  @override
  String get peerSaved =>
      'साथी जुड़ गया। ऐप फिर से शुरू होने पर, यदि आपका रिले कॉन्फ़िगर है तो साथी चैट इस्तेमाल होगी।';

  @override
  String get peerCleared =>
      'जोड़ हटा दिया गया। ऐप फिर से शुरू होने पर खुद से चैट इस्तेमाल होगी।';

  @override
  String get peerInvalid =>
      'जोड़ने का कोड जाँचें: यह साथी के डिवाइस का पूरा कोड होना चाहिए, आपका नहीं।';

  @override
  String get peerLoadFailed => 'इस डिवाइस पर जोड़ पढ़ा या सहेजा नहीं जा सका।';

  @override
  String get peerRestartNote =>
      'केवल इस डिवाइस के सुरक्षित भंडार में रखा जाता है। बदलाव ऐप फिर से शुरू होने पर लागू होते हैं, और साथी चैट को आपके कॉन्फ़िगर किए गए रिले की भी ज़रूरत है। भरोसेमंद माध्यम से साथी के साथ फ़िंगरप्रिंट मिलाएँ। दोनों डिवाइसों को एक ही रिले इस्तेमाल करना होगा।';

  @override
  String get peerPairedFingerprint => 'जुड़े साथी का फ़िंगरप्रिंट';

  @override
  String get chatPeerNotice =>
      'साथी चैट: संदेश इस डिवाइस पर आपके जुड़े साथी के लिए सील होकर आपके कॉन्फ़िगर किए गए रिले से भेजे जाते हैं';
}
