// Home chrome l10n (2026-12-31): Q05 census A=16 occurrences in
// team_home_screen.dart extracted to 11 new home* ARB keys (178 ->
// 189) plus settings/chatTitle/knowledge reuse, all 14 locales.
// Member rows stay mock data (C=7), not catalog strings.
// State chips + leader initial extracted 2026-12-31: 5 occurrences
// -> 4 new home* keys (196 -> 200); member task text stays mock data.
import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/l10n/generated/app_localizations.dart';

void main() {
  group('home strings l10n', () {
    test('Arabic catalog preserves the hardcoded Arabic exactly', () {
      final l10n = lookupAppLocalizations(const Locale('ar'));
      expect(l10n.homeTitle, 'مجلس — فريقك');
      expect(l10n.homeLeader, 'القائد');
      expect(l10n.homeLeaderRole, 'يقود الفريق ويراجع');
      expect(l10n.homeWorkingNow, 'شغال الآن');
      expect(
        l10n.homeLeaderTask,
        'بيطبق كل الاستايلات والمصادر على شغلنا، وبيحوّل المخزون '
        'لفايدة فعلية في مجلس.',
      );
      expect(l10n.homeProgressLabel, 'تقدم مهمة التطبيق');
      expect(l10n.homeProgressGates(72, 15, 15), '72% — بوابات 15/15');
      expect(l10n.homeTeamMembers, 'أعضاء الفريق');
      expect(l10n.homeTeamSummary(19), '19 وكيل — الكل بمهام مرقمة');
      expect(l10n.homeNewTask, 'مهمة جديدة');
      expect(l10n.homeNavTeam, 'الفريق');
      expect(l10n.homeLeaderInitial, 'ق');
      expect(l10n.homeStateWorking, 'بينفذ');
      expect(l10n.homeStateThinking, 'بيفكر');
      expect(l10n.homeStateWaiting, 'منتظر');
      // Reused keys carry the exact nav/tooltip Arabic too.
      expect(l10n.settings, 'الإعدادات');
      expect(l10n.chatTitle, 'المحادثة');
      expect(l10n.knowledge, 'المعرفة');
    });

    test('every locale resolves home strings from its own catalog', () {
      final en = lookupAppLocalizations(const Locale('en'));
      for (final locale in AppLocalizations.supportedLocales) {
        final l10n = lookupAppLocalizations(locale);
        final code = locale.languageCode;
        expect(l10n.homeTitle, isNotEmpty, reason: '$code homeTitle');
        expect(l10n.homeLeader, isNotEmpty, reason: '$code homeLeader');
        expect(l10n.homeLeaderRole, isNotEmpty,
            reason: '$code homeLeaderRole');
        expect(l10n.homeWorkingNow, isNotEmpty,
            reason: '$code homeWorkingNow');
        expect(l10n.homeLeaderTask, isNotEmpty,
            reason: '$code homeLeaderTask');
        expect(l10n.homeProgressLabel, isNotEmpty,
            reason: '$code homeProgressLabel');
        expect(l10n.homeProgressGates(72, 15, 15), contains('72'),
            reason: '$code homeProgressGates percent');
        expect(l10n.homeProgressGates(72, 15, 15), contains('15/15'),
            reason: '$code homeProgressGates gates');
        expect(l10n.homeTeamMembers, isNotEmpty,
            reason: '$code homeTeamMembers');
        expect(l10n.homeTeamSummary(19), contains('19'),
            reason: '$code homeTeamSummary');
        expect(l10n.homeNewTask, isNotEmpty, reason: '$code homeNewTask');
        expect(l10n.homeNavTeam, isNotEmpty, reason: '$code homeNavTeam');
        expect(l10n.homeLeaderInitial, isNotEmpty,
            reason: '$code homeLeaderInitial');
        expect(l10n.homeStateWorking, isNotEmpty,
            reason: '$code homeStateWorking');
        expect(l10n.homeStateThinking, isNotEmpty,
            reason: '$code homeStateThinking');
        expect(l10n.homeStateWaiting, isNotEmpty,
            reason: '$code homeStateWaiting');
        if (code != 'en') {
          // No silent English fallback for the home chrome.
          expect(l10n.homeTitle, isNot(en.homeTitle),
              reason: '$code homeTitle must not fall back to English');
          expect(l10n.homeTeamMembers, isNot(en.homeTeamMembers),
              reason: '$code homeTeamMembers must not fall back');
          expect(l10n.homeNewTask, isNot(en.homeNewTask),
              reason: '$code homeNewTask must not fall back');
          expect(l10n.homeLeaderTask, isNot(en.homeLeaderTask),
              reason: '$code homeLeaderTask must not fall back');
          expect(l10n.homeStateWorking, isNot(en.homeStateWorking),
              reason: '$code homeStateWorking must not fall back');
          expect(l10n.homeStateThinking, isNot(en.homeStateThinking),
              reason: '$code homeStateThinking must not fall back');
          expect(l10n.homeStateWaiting, isNot(en.homeStateWaiting),
              reason: '$code homeStateWaiting must not fall back');
        }
      }
    });
  });
}
