// O3 lane-a11y gate: TalkBack / Switch Access semantics contract.
// Drop into tree/app/test/. Each test names the REPORT.md finding it
// guards; a failure here is a named accessibility defect, not noise.
// Real-device TalkBack/Switch Access runs stay NOT_RUN until a device
// pass exists — this gate covers the semantics tree both services read.
import 'package:flutter/material.dart';
import 'package:flutter/semantics.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/knowledge/knowledge_detail_screen.dart';
import 'package:majlis_app/features/knowledge/knowledge_list_screen.dart';
import 'package:majlis_app/features/knowledge/knowledge_models.dart';
import 'package:majlis_app/features/knowledge/knowledge_repository.dart';
import 'package:majlis_app/features/knowledge/knowledge_strings.dart';
import 'package:majlis_app/main.dart';

import 'features/knowledge/knowledge_strings_fixtures.dart';

List<SemanticsNode> allNodes(WidgetTester tester) {
  final root =
      tester.binding.pipelineOwner.semanticsOwner!.rootSemanticsNode!;
  final out = <SemanticsNode>[];
  void walk(SemanticsNode n) {
    out.add(n);
    n.visitChildren((c) {
      walk(c);
      return true;
    });
  }

  walk(root);
  return out;
}

SemanticsData nodeFor(WidgetTester tester, String label) {
  final matches = allNodes(tester)
      .map((n) => n.getSemanticsData())
      .where((d) => d.label == label)
      .toList();
  expect(matches, isNotEmpty, reason: 'no semantics node labelled "$label"');
  return matches.first;
}

Future<void> pumpApp(WidgetTester tester) async {
  tester.view.physicalSize = const Size(430, 932);
  tester.view.devicePixelRatio = 1.0;
  addTearDown(tester.view.reset);
  // Arabic labels asserted below: pin ar (device locale would
  // resolve English now that home chrome is localized).
  await tester.pumpWidget(const MajlisApp(locale: Locale('ar')));
  await tester.pump(const Duration(milliseconds: 500));
}

KnowledgeItem sampleItem() => KnowledgeItem(
      id: '1',
      name: 'تقرير.pdf',
      kind: KnowledgeKind.document,
      sizeBytes: 2048,
      owner: 'القائد',
      addedAt: DateTime(2026, 12, 28),
    );

Widget darkHost(Widget child) => MaterialApp(
      // Same brightness as MajlisApp: knowledge screens paint a light
      // surface over it, which is exactly what the contrast check guards.
      theme: ThemeData(brightness: Brightness.dark, useMaterial3: true),
      home: Directionality(textDirection: TextDirection.rtl, child: child),
    );

void main() {
  testWidgets('O3-02 home nav items are buttons, active one selected',
      (tester) async {
    final h = tester.ensureSemantics();
    await pumpApp(tester);
    for (final label in ['المحادثة', 'المعرفة', 'الإعدادات']) {
      final d = nodeFor(tester, label);
      expect(d.hasFlag(SemanticsFlag.isButton), isTrue,
          reason: 'nav "$label" must announce as a button (TalkBack) '
              'and scan as an action (Switch Access)');
    }
    final active = nodeFor(tester, 'الفريق');
    expect(active.hasFlag(SemanticsFlag.isSelected), isTrue,
        reason: 'active nav tab must announce its selected state');
    h.dispose();
  });

  testWidgets('O3-02 primary GoldAction announces as a button',
      (tester) async {
    final h = tester.ensureSemantics();
    await pumpApp(tester);
    final d = nodeFor(tester, 'مهمة جديدة');
    expect(d.hasFlag(SemanticsFlag.isButton), isTrue);
    h.dispose();
  });

  testWidgets('O3-03 home title is a heading', (tester) async {
    final h = tester.ensureSemantics();
    await pumpApp(tester);
    final d = nodeFor(tester, 'مجلس — فريقك');
    expect(d.hasFlag(SemanticsFlag.isHeader), isTrue,
        reason: 'TalkBack heading navigation must find the home title');
    h.dispose();
  });

  testWidgets('O3-04 settings switch is exactly one labelled toggle node',
      (tester) async {
    final h = tester.ensureSemantics();
    await pumpApp(tester);
    await tester.tap(find.byTooltip('الإعدادات').first);
    await tester.pump(const Duration(milliseconds: 800));
    final toggles = allNodes(tester)
        .map((n) => n.getSemanticsData())
        .where((d) => d.hasFlag(SemanticsFlag.hasToggledState))
        .toList();
    expect(toggles, hasLength(1),
        reason: 'one switch, one TalkBack stop, one Switch Access target; '
            'got ${toggles.map((d) => '"${d.label}"').toList()}');
    expect(toggles.single.label, contains('وضع المحترفين'));
    h.dispose();
  });

  testWidgets('O3-05 knowledge loading skeleton has no empty stops',
      (tester) async {
    final h = tester.ensureSemantics();
    tester.view.physicalSize = const Size(430, 932);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);
    final repo = _SlowRepository();
    await tester.pumpWidget(darkHost(KnowledgeListScreen(
        repository: repo, strings: const ArabicKnowledgeStrings())));
    await tester.pump(const Duration(milliseconds: 100));
    final emptyStops = allNodes(tester)
        .map((n) => n.getSemanticsData())
        .where((d) =>
            d.label.isEmpty &&
            d.tooltip.isEmpty &&
            d.hasFlag(SemanticsFlag.hasSelectedState) &&
            !d.hasFlag(SemanticsFlag.isButton))
        .toList();
    expect(emptyStops, isEmpty,
        reason: 'skeleton placeholder rows must be ExcludeSemantics; '
            'only the liveRegion loading label may be spoken');
    repo.complete();
    await tester.pump(const Duration(milliseconds: 100));
    h.dispose();
  });

  testWidgets('O3-01/O3-06 knowledge detail tap targets + contrast',
      (tester) async {
    final h = tester.ensureSemantics();
    tester.view.physicalSize = const Size(430, 932);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(darkHost(KnowledgeDetailScreen(
      item: sampleItem(),
      strings: const ArabicKnowledgeStrings(),
      repository: InMemoryKnowledgeRepository(KnowledgeSnapshot(
        items: [sampleItem()],
        usedBytes: 2048,
        totalBytes: 200 * 1024 * 1024,
        fetchedAt: DateTime(2026, 12, 30),
      )),
    )));
    await tester.pump(const Duration(milliseconds: 500));
    await expectLater(tester, meetsGuideline(androidTapTargetGuideline));
    await expectLater(tester, meetsGuideline(labeledTapTargetGuideline));
    await expectLater(tester, meetsGuideline(textContrastGuideline));
    h.dispose();
  });
}

class _SlowRepository implements KnowledgeRepository {
  final _snapshot = KnowledgeSnapshot(
    items: const [],
    usedBytes: 0,
    totalBytes: 200 * 1024 * 1024,
    fetchedAt: DateTime(2026, 12, 30),
  );
  bool _done = false;
  void complete() => _done = true;

  @override
  Future<KnowledgeSnapshot> load() async {
    while (!_done) {
      await Future<void>.delayed(const Duration(milliseconds: 10));
    }
    return _snapshot;
  }

  @override
  Future<KnowledgeSnapshot> refresh() => load();
  @override
  Future<void> cancelLocalUpload(String itemId) async {}
  @override
  Future<void> retryLocalUpload(String itemId) async {}
  @override
  Future<void> removeLocalItem(String itemId) async {}
}
