import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/activity/activity.dart';

import 'activity_harness.dart';

void main() {
  testWidgets('Simple index lists 14 incl. help + accessibility',
      (tester) async {
    await pumpIndex(tester, proMode: false);
    expect(find.byType(ListTile), findsNWidgets(14));
    await tester.scrollUntilVisible(find.text('المساعدة'), 200);
    expect(find.text('المساعدة'), findsOneWidget);
    await tester.scrollUntilVisible(find.text('إمكانية الوصول'), 200);
    expect(find.text('إمكانية الوصول'), findsOneWidget);
    expect(find.text('سجل التدقيق'), findsNothing);
  });

  testWidgets('Pro index lists all 21', (tester) async {
    await pumpIndex(tester, proMode: true);
    expect(find.byType(ListTile), findsNWidgets(21));
    await tester.scrollUntilVisible(find.text('التصدير'), 200);
    expect(find.text('التصدير'), findsOneWidget);
  });

  testWidgets('every catalog screen renders its title (21/21)',
      (tester) async {
    for (final spec in ActivityCatalog.screens) {
      await pumpActivity(tester, spec);
      expect(find.text(spec.title), findsOneWidget, reason: spec.id);
      expect(find.text('لسا مفيش نشاط هنا'), findsOneWidget,
          reason: spec.id);
    }
  });

  testWidgets('events render once even when ingested twice',
      (tester) async {
    final spec = ActivityCatalog.byId('overview')!;
    final c = await pumpActivity(tester, spec, events: [ev('a')]);
    c.ingest([ev('a')]);
    await tester.pumpAndSettle();
    expect(find.text('حدث a'), findsOneWidget);
  });
}
