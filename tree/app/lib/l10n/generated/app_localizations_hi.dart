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
}
