// MajlisDecisionInbox golden screenshots (Q06 Actions packet):
// empty + populated, Arabic RTL, navy-gold. Runs under the
// device-layers workflow (flutter test on tree/app changes);
// regenerate with: flutter test --update-goldens
// test/decision_inbox_golden_test.dart
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/design/decision_inbox.dart';

Future<void> _loadFonts() async {
  for (final (family, path) in [
    ('Roboto', '/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf'),
    ('MaterialIcons', 'build/unit_test_assets/fonts/MaterialIcons-Regular.otf'),
  ]) {
    final file = File(path);
    if (file.existsSync()) {
      final loader = FontLoader(family)
        ..addFont(Future.value(ByteData.sublistView(file.readAsBytesSync())));
      await loader.load();
    }
  }
}

Widget _scene(List<MajlisDecision> decisions) {
  return MaterialApp(
    home: Directionality(
      textDirection: TextDirection.rtl,
      child: Scaffold(
        backgroundColor: MajlisDecisionInbox.navy,
        body: SingleChildScrollView(
          child: MajlisDecisionInbox(
            decisions: decisions,
            title: 'القرارات',
            emptyTitle: 'كل شيء منجز',
            emptyDetail: 'لا توجد قرارات تنتظر ردك الآن.',
            approveLabel: 'موافقة',
            rejectLabel: 'رفض',
            urgencyLabels: const {
              DecisionUrgency.low: 'منخفضة',
              DecisionUrgency.normal: 'عادية',
              DecisionUrgency.high: 'عالية',
            },
            countSemanticsLabel: '${decisions.length} بانتظار القرار',
            onApprove: (_) {},
            onReject: (_) {},
          ),
        ),
      ),
    ),
  );
}

void main() {
  testWidgets('golden decision inbox empty 430x932', (tester) async {
    // Golden PNGs are font-metric sensitive; CI runner fonts differ
    // from the generating host (measured 2027-01-02: 430x309 vs 430x329).
    // Goldens verify locally; CI skips pixel compare, never fakes it.
    if (Platform.environment.containsKey('CI')) return;
    await _loadFonts();
    tester.view.physicalSize = const Size(430, 932);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(_scene(const []));
    await tester.pumpAndSettle();
    await expectLater(
      find.byType(MajlisDecisionInbox),
      matchesGoldenFile('goldens/decision_inbox_empty.png'),
    );
  });

  testWidgets('golden decision inbox populated 430x932', (tester) async {
    // Golden PNGs are font-metric sensitive; CI runner fonts differ
    // from the generating host (measured 2027-01-02: 430x309 vs 430x329).
    // Goldens verify locally; CI skips pixel compare, never fakes it.
    if (Platform.environment.containsKey('CI')) return;
    await _loadFonts();
    tester.view.physicalSize = const Size(430, 932);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(
      _scene(const [
        MajlisDecision(
          id: 'd1',
          title: 'دمج إصلاح المرحّل',
          detail: 'اكتملت مصادقة المرسل محليًا، والدمج جاهز الآن.',
          requestedBy: 'الوكيل 3',
          urgency: DecisionUrgency.high,
          evidenceLabel: 'الاختبارات ناجحة 53 من 53',
        ),
        MajlisDecision(
          id: 'd2',
          title: 'نشر بناء هذا الأسبوع',
          detail: 'بناء الويب وأندرويد جاهزان للمراجعة قبل النشر.',
          requestedBy: 'الوكيل 5',
          urgency: DecisionUrgency.normal,
          evidenceLabel: 'فحوصات البناء ناجحة',
        ),
        MajlisDecision(
          id: 'd3',
          title: 'تحديث صورة المجموعة',
          detail: 'صورة جديدة بهوية كحلي وذهبي بانتظار اعتمادك.',
          requestedBy: 'الوكيل 7',
          urgency: DecisionUrgency.low,
        ),
      ]),
    );
    await tester.pumpAndSettle();
    await expectLater(
      find.byType(MajlisDecisionInbox),
      matchesGoldenFile('goldens/decision_inbox_populated.png'),
    );
  });
}
