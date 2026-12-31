import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/knowledge/knowledge.dart';

import 'knowledge_strings_fixtures.dart';

KnowledgeSnapshot snap(List<KnowledgeItem> items) => KnowledgeSnapshot(
      items: items,
      usedBytes: 1024,
      totalBytes: 200 * 1024 * 1024,
      fetchedAt: DateTime(2026, 12, 24, 22),
    );

KnowledgeItem sample(String name) => KnowledgeItem(
      id: name, name: name, kind: KnowledgeKind.document,
      owner: 'DreamScape Muse 8', sizeBytes: 4418,
      addedAt: DateTime(2026, 12, 24, 20),
      replacedAt: DateTime(2026, 12, 24, 21),
    );

Widget host(Widget child, {bool rtl = true, double textScale = 1}) {
  return MaterialApp(
    home: Directionality(
      textDirection: rtl ? TextDirection.rtl : TextDirection.ltr,
      child: MediaQuery(
        data: MediaQueryData(textScaler: TextScaler.linear(textScale)),
        child: child,
      ),
    ),
  );
}

void main() {
  testWidgets('Arabic RTL list shows title, search, replaced badge',
      (tester) async {
    tester.view.physicalSize = const Size(390, 844);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(host(KnowledgeListScreen(
      repository: InMemoryKnowledgeRepository(snap([sample('MUSE8-STATUS.md')])),
      strings: const ArabicKnowledgeStrings(),
      now: DateTime(2026, 12, 24, 22),
    )));
    await tester.pumpAndSettle();
    expect(find.text('المعرفة والملفات'), findsOneWidget);
    expect(find.text('مستبدل'), findsOneWidget);
    expect(find.byType(TextField), findsOneWidget);
  });

  testWidgets('empty state, English LTR', (tester) async {
    await tester.pumpWidget(host(
      KnowledgeListScreen(
        repository: InMemoryKnowledgeRepository(snap([])),
        strings: const EnglishKnowledgeStrings(),
      ),
      rtl: false,
    ));
    await tester.pumpAndSettle();
    expect(find.text('No files yet'), findsOneWidget);
    // R2: empty-state action is Refresh, not Retry.
    expect(find.text('Refresh'), findsOneWidget);
  });

  testWidgets('network error state offers retry, no raw code',
      (tester) async {
    await tester.pumpWidget(host(KnowledgeListScreen(
      repository: InMemoryKnowledgeRepository(snap([]),
          failWith: const KnowledgeLoadException('تعذر الاتصال بالخادم')),
      strings: const ArabicKnowledgeStrings(),
    )));
    await tester.pumpAndSettle();
    expect(find.text('تعذر الاتصال بالخادم'), findsOneWidget);
    expect(find.text('إعادة المحاولة'), findsOneWidget);
  });

  testWidgets('no-permission detail leaks no content', (tester) async {
    final locked = KnowledgeItem(
      id: 'secret', name: 'secret.md', kind: KnowledgeKind.document,
      owner: 'Leader', sizeBytes: 10, addedAt: DateTime(2026, 12, 24),
      canOpen: false, previewText: 'must not show',
    );
    await tester.pumpWidget(host(KnowledgeDetailScreen(
      item: locked,
      strings: const ArabicKnowledgeStrings(),
      repository: InMemoryKnowledgeRepository(snap([])),
    )));
    expect(find.text('لا صلاحية لفتح هذا البند'), findsOneWidget);
    expect(find.text('must not show'), findsNothing);
  });

  testWidgets('large text 200% list does not overflow', (tester) async {
    tester.view.physicalSize = const Size(390, 844);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(host(
      KnowledgeListScreen(
        repository: InMemoryKnowledgeRepository(
            snap([sample('I14-MUSE8-KNOWLEDGE-FILES-UX.md')])),
        strings: const ArabicKnowledgeStrings(),
        now: DateTime(2026, 12, 24, 22),
      ),
      textScale: 2,
    ));
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);
  });
  r1r5WidgetTests();
  slice2AdapterWidgetTests();
  slice3DetailWidgetTests();
  slice4PaginationStaleWidgetTests();
  slice5ReturnAndDetailStaleWidgetTests();
}

void r1r5WidgetTests() {
  testWidgets('updates controller raises banner with View label (R2/R3)',
      (tester) async {
    final controller = KnowledgeUpdatesController();
    addTearDown(controller.dispose);
    await tester.pumpWidget(host(KnowledgeListScreen(
      repository: InMemoryKnowledgeRepository(snap([sample('a.md')])),
      strings: const ArabicKnowledgeStrings(),
      now: DateTime(2026, 12, 24, 22),
      updatesController: controller,
    )));
    await tester.pumpAndSettle();
    expect(find.text('توجد تحديثات جديدة'), findsNothing);
    controller.notifyBackgroundChange();
    await tester.pumpAndSettle();
    expect(find.text('توجد تحديثات جديدة'), findsOneWidget);
    expect(find.text('عرض'), findsOneWidget);
    expect(find.text('عرض الكل'), findsNothing);
  });

  testWidgets('cached copy error banner shows reason and time (R3)',
      (tester) async {
    final cached = snap([sample('MUSE8-STATUS.md')]);
    await tester.pumpWidget(host(KnowledgeListScreen(
      repository: InMemoryKnowledgeRepository(cached,
          failWith: KnowledgeLoadException('تعذر الاتصال بالخادم',
              cached: cached)),
      strings: const ArabicKnowledgeStrings(),
      now: DateTime(2026, 12, 24, 22),
    )));
    await tester.pumpAndSettle();
    expect(find.textContaining('نسخة محفوظة'), findsOneWidget);
    expect(find.textContaining('تعذر الاتصال بالخادم'), findsOneWidget);
    expect(find.byType(ListTile), findsWidgets);
  });

  testWidgets('row: one semantics label with relative time (R4)',
      (tester) async {
    final semantics = tester.ensureSemantics();
    final item = KnowledgeItem(
      id: 'x', name: 'I14-MUSE8-KNOWLEDGE-FILES-UX.md',
      kind: KnowledgeKind.document, owner: 'DreamScape Muse 8',
      sizeBytes: 15143, addedAt: DateTime(2026, 12, 24, 18),
      replacedAt: DateTime(2026, 12, 24, 20),
    );
    await tester.pumpWidget(host(KnowledgeListScreen(
      repository: InMemoryKnowledgeRepository(snap([item])),
      strings: const ArabicKnowledgeStrings(),
      now: DateTime(2026, 12, 24, 22),
    )));
    await tester.pumpAndSettle();
    // Relative time is visible in the row subtitle.
    expect(find.textContaining('قبل ساعتين'), findsOneWidget);
    final node = tester.getSemantics(find.byType(ListTile).first);
    expect(node.label, contains('قبل ساعتين'));
    expect(node.label, contains('مستبدل'));
    expect(node.label, contains('I14-MUSE8-KNOWLEDGE-FILES-UX.md'));
    semantics.dispose();
  });

  testWidgets('external-link dialog cancel label is Cancel (R2)',
      (tester) async {
    final item = KnowledgeItem(
      id: 'l', name: 'link-note.md', kind: KnowledgeKind.link,
      owner: 'Leader', sizeBytes: 10, addedAt: DateTime(2026, 12, 24),
      url: Uri.parse('https://example.com/page'),
    );
    await tester.pumpWidget(host(KnowledgeDetailScreen(
      item: item,
      strings: const ArabicKnowledgeStrings(),
      repository: InMemoryKnowledgeRepository(snap([])),
    )));
    await tester.tap(find.textContaining('example.com').first);
    await tester.pumpAndSettle();
    expect(find.text('إلغاء'), findsOneWidget);
    expect(find.text('مسح البحث'), findsNothing);
  });
}

void slice2AdapterWidgetTests() {
  testWidgets('adapter: loading skeleton then ready list', (tester) async {
    final fake = FakeKnowledgeRepositoryAdapter(
      snap([sample('MUSE8-STATUS.md')]),
      latency: const Duration(milliseconds: 100),
    );
    await tester.pumpWidget(host(KnowledgeListScreen(
      repository: fake,
      adapter: fake,
      strings: const ArabicKnowledgeStrings(),
      now: DateTime(2026, 12, 24, 22),
    )));
    await tester.pump();
    expect(find.text('المعرفة والملفات'), findsOneWidget);
    expect(find.textContaining('MUSE8-STATUS'), findsNothing);
    await tester.pumpAndSettle();
    expect(find.textContaining('MUSE8-STATUS'), findsWidgets);
    expect(fake.listCalls, 1);
  });

  testWidgets('adapter: empty snapshot shows empty state', (tester) async {
    final fake = FakeKnowledgeRepositoryAdapter(snap([]));
    await tester.pumpWidget(host(
      KnowledgeListScreen(
        repository: fake,
        adapter: fake,
        strings: const EnglishKnowledgeStrings(),
      ),
      rtl: false,
    ));
    await tester.pumpAndSettle();
    expect(find.text('No files yet'), findsOneWidget);
    expect(find.text('Refresh'), findsOneWidget);
  });

  testWidgets('adapter: search with no match shows no-results',
      (tester) async {
    final fake =
        FakeKnowledgeRepositoryAdapter(snap([sample('MUSE8-STATUS.md')]));
    await tester.pumpWidget(host(KnowledgeListScreen(
      repository: fake,
      adapter: fake,
      strings: const ArabicKnowledgeStrings(),
      now: DateTime(2026, 12, 24, 22),
    )));
    await tester.pumpAndSettle();
    await tester.enterText(find.byType(TextField), 'zzz');
    await tester.pumpAndSettle();
    expect(find.textContaining('لا نتائج'), findsOneWidget);
    expect(fake.lastQuery, 'zzz');
  });

  testWidgets('adapter: search error banners, retry recovers',
      (tester) async {
    final fake =
        FakeKnowledgeRepositoryAdapter(snap([sample('MUSE8-STATUS.md')]));
    await tester.pumpWidget(host(KnowledgeListScreen(
      repository: fake,
      adapter: fake,
      strings: const ArabicKnowledgeStrings(),
      now: DateTime(2026, 12, 24, 22),
    )));
    await tester.pumpAndSettle();
    fake.nextFailure = const KnowledgeLoadException('تعذر الاتصال بالخادم');
    await tester.enterText(find.byType(TextField), 'MUSE8');
    await tester.pumpAndSettle();
    expect(find.textContaining('تعذر الاتصال بالخادم'), findsOneWidget);
    expect(find.textContaining('نسخة محفوظة'), findsOneWidget);
    await tester.tap(find.text('إعادة المحاولة'));
    await tester.pumpAndSettle();
    expect(find.textContaining('تعذر الاتصال بالخادم'), findsNothing);
    expect(find.textContaining('MUSE8-STATUS'), findsWidgets);
  });

  testWidgets('adapter R3: swapping adapter reloads, null falls back',
      (tester) async {
    final first = FakeKnowledgeRepositoryAdapter(snap([sample('FIRST.md')]));
    final second =
        FakeKnowledgeRepositoryAdapter(snap([sample('SECOND.md')]));
    Widget screen(KnowledgeRepositoryAdapter? adapter) =>
        host(KnowledgeListScreen(
          repository: first,
          adapter: adapter,
          strings: const ArabicKnowledgeStrings(),
          now: DateTime(2026, 12, 24, 22),
        ));
    await tester.pumpWidget(screen(first));
    await tester.pumpAndSettle();
    expect(find.textContaining('FIRST'), findsWidgets);
    // Swapped adapter: new controller, reload from the new adapter.
    await tester.pumpWidget(screen(second));
    await tester.pumpAndSettle();
    expect(second.listCalls, 1);
    expect(find.textContaining('SECOND'), findsWidgets);
    expect(find.textContaining('FIRST'), findsNothing);
    // Adapter becomes null: legacy repository path reloads.
    await tester.pumpWidget(screen(null));
    await tester.pumpAndSettle();
    expect(find.textContaining('FIRST'), findsWidgets);
    expect(find.textContaining('SECOND'), findsNothing);
  });

  testWidgets('adapter: tapping a row opens detail fetched by id',
      (tester) async {
    final fake =
        FakeKnowledgeRepositoryAdapter(snap([sample('MUSE8-STATUS.md')]));
    await tester.pumpWidget(host(KnowledgeListScreen(
      repository: fake,
      adapter: fake,
      strings: const ArabicKnowledgeStrings(),
      now: DateTime(2026, 12, 24, 22),
    )));
    await tester.pumpAndSettle();
    await tester.tap(find.byType(ListTile).first);
    await tester.pumpAndSettle();
    expect(fake.detailCalls, 1);
    expect(find.text('نسخ الاسم'), findsOneWidget);
  });
}

void slice3DetailWidgetTests() {
  testWidgets('detail adapter: seed, fetched preview, not-found, retry',
      (tester) async {
    final seed = sample('MUSE8-STATUS.md');
    final fetched = KnowledgeItem(
      id: seed.id, name: seed.name, kind: seed.kind, owner: seed.owner,
      sizeBytes: seed.sizeBytes, addedAt: seed.addedAt,
      replacedAt: seed.replacedAt, previewText: 'fetched preview text',
    );
    final fake = FakeKnowledgeRepositoryAdapter(snap([fetched]),
        latency: const Duration(milliseconds: 100));
    await tester.pumpWidget(host(KnowledgeDetailScreen(
      item: seed,
      strings: const ArabicKnowledgeStrings(),
      repository: fake,
      adapter: fake,
    )));
    await tester.pump();
    // Seed visible with a progress bar while the fetch runs.
    expect(find.byType(LinearProgressIndicator), findsOneWidget);
    expect(find.text('fetched preview text'), findsNothing);
    await tester.pumpAndSettle();
    expect(find.text('fetched preview text'), findsOneWidget);
    expect(fake.detailCalls, 1);
    // Unknown id lands in the not-found state with retry.
    await tester.pumpWidget(host(KnowledgeDetailScreen(
      item: sample('GONE.md'),
      strings: const ArabicKnowledgeStrings(),
      repository: fake,
      adapter: fake,
    )));
    await tester.pumpAndSettle();
    expect(find.text('هذا البند لم يعد موجودًا'), findsOneWidget);
    expect(find.text('إعادة المحاولة'), findsOneWidget);
    // R1: tapping retry in the not-found state refetches by the seed id;
    // once the item is back the detail shows instead of staying dead.
    fake.snapshot = snap([fetched, sample('GONE.md')]);
    await tester.tap(find.text('إعادة المحاولة'));
    await tester.pumpAndSettle();
    expect(find.text('هذا البند لم يعد موجودًا'), findsNothing);
    expect(find.text('GONE.md'), findsWidgets);
  });

  testWidgets('detail adapter: error banners over seed, retry recovers',
      (tester) async {
    final seed = sample('MUSE8-STATUS.md');
    final fake = FakeKnowledgeRepositoryAdapter(snap([seed]),
        nextFailure:
            const KnowledgeLoadException('تعذر الاتصال بالخادم'));
    await tester.pumpWidget(host(KnowledgeDetailScreen(
      item: seed,
      strings: const ArabicKnowledgeStrings(),
      repository: fake,
      adapter: fake,
    )));
    await tester.pumpAndSettle();
    expect(find.text('تعذر الاتصال بالخادم'), findsOneWidget);
    expect(find.text('نسخ الاسم'), findsOneWidget); // seed still shown
    await tester.tap(find.text('إعادة المحاولة'));
    await tester.pumpAndSettle();
    expect(find.text('تعذر الاتصال بالخادم'), findsNothing);
  });

  testWidgets('legacy then adapter: no stale legacy items while loading',
      (tester) async {
    final legacy =
        InMemoryKnowledgeRepository(snap([sample('LEGACY.md')]));
    final fake = FakeKnowledgeRepositoryAdapter(
      snap([sample('ADAPTER.md')]),
      latency: const Duration(milliseconds: 100),
    );
    Widget screen(KnowledgeRepositoryAdapter? adapter) =>
        host(KnowledgeListScreen(
          repository: legacy,
          adapter: adapter,
          strings: const ArabicKnowledgeStrings(),
          now: DateTime(2026, 12, 24, 22),
        ));
    await tester.pumpWidget(screen(null));
    await tester.pumpAndSettle();
    expect(find.textContaining('LEGACY'), findsWidgets);
    // Adapter appears after a legacy period: while it loads, the
    // legacy snapshot must not show through (_snapshot fix).
    await tester.pumpWidget(screen(fake));
    await tester.pump();
    expect(find.textContaining('LEGACY'), findsNothing);
    expect(find.textContaining('ADAPTER'), findsNothing);
    await tester.pumpAndSettle();
    expect(find.textContaining('ADAPTER'), findsWidgets);
    expect(find.textContaining('LEGACY'), findsNothing);
  });

  testWidgets('search state: filter change keeps the active query',
      (tester) async {
    final mine = KnowledgeItem(
      id: 'm', name: 'alpha-mine.md', kind: KnowledgeKind.document,
      owner: 'DreamScape Muse 8', sizeBytes: 10, isMine: true,
      addedAt: DateTime(2026, 12, 24, 20),
    );
    final fake = FakeKnowledgeRepositoryAdapter(
        snap([mine, sample('alpha-other.md')]));
    await tester.pumpWidget(host(KnowledgeListScreen(
      repository: fake,
      adapter: fake,
      strings: const ArabicKnowledgeStrings(),
      now: DateTime(2026, 12, 24, 22),
    )));
    await tester.pumpAndSettle();
    await tester.enterText(find.byType(TextField), 'alpha');
    await tester.pumpAndSettle();
    expect(fake.lastQuery, 'alpha');
    await tester.tap(find.text('ملفاتي'));
    await tester.pumpAndSettle();
    // Query preserved across the filter change; only mine remains.
    expect(fake.lastQuery, 'alpha');
    expect(find.textContaining('alpha-mine'), findsWidgets);
    expect(find.textContaining('alpha-other'), findsNothing);
  });
}

/// Slice 4 fixtures: [count] items, item-00 newest so the newest
/// sort order is deterministic.
List<KnowledgeItem> manyItems(int count) => [
      for (var i = 0; i < count; i++)
        KnowledgeItem(
          id: 'item-$i',
          name: 'item-${i.toString().padLeft(2, '0')}.md',
          kind: KnowledgeKind.document,
          owner: 'Muse 8',
          sizeBytes: 100 + i,
          addedAt: DateTime(2026, 12, 24, 20).subtract(Duration(minutes: i)),
        ),
    ];

KnowledgeSnapshot cachedSnap(List<KnowledgeItem> items, DateTime fetchedAt) =>
    KnowledgeSnapshot(
      items: items,
      usedBytes: 1024,
      totalBytes: 200 * 1024 * 1024,
      fetchedAt: fetchedAt,
      fromCache: true,
    );

void slice4PaginationStaleWidgetTests() {
  void phoneView(WidgetTester tester) {
    tester.view.physicalSize = const Size(390, 844);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
  }

  testWidgets('pagination adapter: large list shows first page + footer',
      (tester) async {
    phoneView(tester);
    final fake = FakeKnowledgeRepositoryAdapter(snap(manyItems(7)));
    await tester.pumpWidget(host(KnowledgeListScreen(
      repository: fake,
      adapter: fake,
      strings: const ArabicKnowledgeStrings(),
      now: DateTime(2026, 12, 24, 22),
      paginationPageSize: 3,
    )));
    await tester.pumpAndSettle();
    expect(find.textContaining('item-00'), findsWidgets);
    expect(find.textContaining('item-02'), findsWidgets);
    // Beyond the first page: not built at all, not just off-screen.
    expect(find.textContaining('item-03'), findsNothing);
    expect(find.text('عرض المزيد — يُعرض 3 من 7'), findsOneWidget);
  });

  testWidgets('pagination legacy: tap load more reveals next page',
      (tester) async {
    phoneView(tester);
    await tester.pumpWidget(host(KnowledgeListScreen(
      repository: InMemoryKnowledgeRepository(snap(manyItems(7))),
      strings: const ArabicKnowledgeStrings(),
      now: DateTime(2026, 12, 24, 22),
      paginationPageSize: 3,
    )));
    await tester.pumpAndSettle();
    await tester.tap(find.text('عرض المزيد — يُعرض 3 من 7'));
    await tester.pumpAndSettle();
    expect(find.textContaining('item-05'), findsWidgets);
    expect(find.text('عرض المزيد — يُعرض 6 من 7'), findsOneWidget);
    await tester.tap(find.text('عرض المزيد — يُعرض 6 من 7'));
    await tester.pumpAndSettle();
    expect(find.textContaining('item-06'), findsWidgets);
    // Fully revealed: the footer is gone.
    expect(find.textContaining('عرض المزيد'), findsNothing);
  });

  testWidgets('pagination: search change resets to the first page',
      (tester) async {
    phoneView(tester);
    await tester.pumpWidget(host(KnowledgeListScreen(
      repository: InMemoryKnowledgeRepository(snap(manyItems(7))),
      strings: const ArabicKnowledgeStrings(),
      now: DateTime(2026, 12, 24, 22),
      paginationPageSize: 3,
    )));
    await tester.pumpAndSettle();
    await tester.tap(find.text('عرض المزيد — يُعرض 3 من 7'));
    await tester.pumpAndSettle();
    expect(find.text('عرض المزيد — يُعرض 6 من 7'), findsOneWidget);
    // Same 7 matches, but a new query is a new result set.
    await tester.enterText(find.byType(TextField), 'item');
    await tester.pumpAndSettle();
    expect(find.text('عرض المزيد — يُعرض 3 من 7'), findsOneWidget);
    expect(find.textContaining('item-03'), findsNothing);
  });

  testWidgets('stale cache: banner with cached time, refresh reloads',
      (tester) async {
    phoneView(tester);
    final stale = cachedSnap(
        [sample('MUSE8-STATUS.md')], DateTime(2026, 12, 25, 9));
    final fake = FakeKnowledgeRepositoryAdapter(stale);
    await tester.pumpWidget(host(KnowledgeListScreen(
      repository: fake,
      adapter: fake,
      strings: const ArabicKnowledgeStrings(),
      now: DateTime(2026, 12, 25, 10),
    )));
    await tester.pumpAndSettle();
    expect(find.textContaining('نسخة محفوظة قديمة'), findsOneWidget);
    expect(fake.listCalls, 1);
    await tester.tap(find.text('تحديث'));
    await tester.pumpAndSettle();
    // Refresh went through the reload path (the fake returns the
    // same stale snapshot, so the banner honestly stays).
    expect(fake.listCalls, 2);
    expect(find.textContaining('نسخة محفوظة قديمة'), findsOneWidget);
  });

  testWidgets('stale cache: fresh cached copy shows no stale banner',
      (tester) async {
    phoneView(tester);
    final fresh = cachedSnap(
        [sample('MUSE8-STATUS.md')], DateTime(2026, 12, 25, 9, 55));
    await tester.pumpWidget(host(KnowledgeListScreen(
      repository: InMemoryKnowledgeRepository(fresh),
      strings: const ArabicKnowledgeStrings(),
      now: DateTime(2026, 12, 25, 10),
    )));
    await tester.pumpAndSettle();
    expect(find.textContaining('نسخة محفوظة قديمة'), findsNothing);
    expect(find.textContaining('MUSE8-STATUS'), findsWidgets);
  });

  testWidgets('stale cache: error banner takes precedence, no duplicate',
      (tester) async {
    phoneView(tester);
    final stale = cachedSnap(
        [sample('MUSE8-STATUS.md')], DateTime(2026, 12, 25, 9));
    await tester.pumpWidget(host(KnowledgeListScreen(
      repository: InMemoryKnowledgeRepository(stale,
          failWith: KnowledgeLoadException('تعذر الاتصال بالخادم',
              cached: stale)),
      strings: const ArabicKnowledgeStrings(),
      now: DateTime(2026, 12, 25, 10),
    )));
    await tester.pumpAndSettle();
    // The cached-error banner explains the copy; no second stale one.
    expect(find.textContaining('تعذر التحديث'), findsOneWidget);
    expect(find.textContaining('نسخة محفوظة'), findsOneWidget);
    expect(find.textContaining('نسخة محفوظة قديمة'), findsNothing);
  });
}


void slice5ReturnAndDetailStaleWidgetTests() {
  void phoneView(WidgetTester tester) {
    tester.view.physicalSize = const Size(390, 844);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
  }

  testWidgets('return from detail: pagination, search kept, no reload (slice 5)',
      (tester) async {
    phoneView(tester);
    final fake = FakeKnowledgeRepositoryAdapter(snap(manyItems(7)));
    await tester.pumpWidget(host(KnowledgeListScreen(
      repository: fake,
      adapter: fake,
      strings: const ArabicKnowledgeStrings(),
      now: DateTime(2026, 12, 24, 22),
      paginationPageSize: 3,
    )));
    await tester.pumpAndSettle();
    // Search narrows to the same 7, then reveal the second page.
    await tester.enterText(find.byType(TextField), 'item');
    await tester.pumpAndSettle();
    await tester.tap(find.text('عرض المزيد — يُعرض 3 من 7'));
    await tester.pumpAndSettle();
    expect(find.text('عرض المزيد — يُعرض 6 من 7'), findsOneWidget);
    final listCallsBefore = fake.listCalls;
    final searchCallsBefore = fake.searchCalls;
    // Open the first row's detail and come back.
    await tester.tap(find.byType(ListTile).first);
    await tester.pumpAndSettle();
    expect(find.text('نسخ الاسم'), findsOneWidget);
    await tester.pageBack();
    await tester.pumpAndSettle();
    // Same revealed window, same query text, and no list/search
    // reload was issued for the round trip.
    expect(find.text('عرض المزيد — يُعرض 6 من 7'), findsOneWidget);
    expect(find.textContaining('item-05'), findsWidgets);
    final field = tester.widget<TextField>(find.byType(TextField));
    expect(field.controller!.text, 'item');
    expect(fake.listCalls, listCallsBefore);
    expect(fake.searchCalls, searchCallsBefore);
  });

  testWidgets('detail stale cache: banner with cached time (slice 5)',
      (tester) async {
    phoneView(tester);
    final stale = cachedSnap(
        [sample('MUSE8-STATUS.md')], DateTime(2026, 12, 25, 9));
    await tester.pumpWidget(host(KnowledgeDetailScreen(
      item: sample('MUSE8-STATUS.md'),
      strings: const ArabicKnowledgeStrings(),
      repository: InMemoryKnowledgeRepository(stale),
      snapshot: stale,
      now: DateTime(2026, 12, 25, 10),
    )));
    await tester.pumpAndSettle();
    expect(find.textContaining('نسخة محفوظة قديمة'), findsOneWidget);
    expect(find.text('تحديث'), findsOneWidget);
  });

  testWidgets('detail stale cache: refresh reloads and clears (slice 5)',
      (tester) async {
    phoneView(tester);
    final item = sample('MUSE8-STATUS.md');
    final stale = cachedSnap([item], DateTime(2026, 12, 25, 9));
    final repo = InMemoryKnowledgeRepository(stale);
    await tester.pumpWidget(host(KnowledgeDetailScreen(
      item: item,
      strings: const ArabicKnowledgeStrings(),
      repository: repo,
      snapshot: stale,
      now: DateTime(2026, 12, 25, 10),
    )));
    await tester.pumpAndSettle();
    expect(find.textContaining('نسخة محفوظة قديمة'), findsOneWidget);
    // The repository now returns a fresh copy; refresh re-reads it.
    repo.snapshot = KnowledgeSnapshot(
      items: [item],
      usedBytes: 1024,
      totalBytes: 200 * 1024 * 1024,
      fetchedAt: DateTime(2026, 12, 25, 10),
    );
    await tester.tap(find.text('تحديث'));
    await tester.pumpAndSettle();
    expect(find.textContaining('نسخة محفوظة قديمة'), findsNothing);
  });

  testWidgets('detail stale cache: fresh copy shows no banner (slice 5)',
      (tester) async {
    phoneView(tester);
    final fresh = cachedSnap(
        [sample('MUSE8-STATUS.md')], DateTime(2026, 12, 25, 9, 55));
    await tester.pumpWidget(host(KnowledgeDetailScreen(
      item: sample('MUSE8-STATUS.md'),
      strings: const ArabicKnowledgeStrings(),
      repository: InMemoryKnowledgeRepository(fresh),
      snapshot: fresh,
      now: DateTime(2026, 12, 25, 10),
    )));
    await tester.pumpAndSettle();
    expect(find.textContaining('نسخة محفوظة قديمة'), findsNothing);
  });

  testWidgets('detail stale cache: newer-version banner wins, no duplicate',
      (tester) async {
    phoneView(tester);
    final stale = cachedSnap(
        [sample('MUSE8-STATUS.md')], DateTime(2026, 12, 25, 9));
    await tester.pumpWidget(host(KnowledgeDetailScreen(
      item: sample('MUSE8-STATUS.md'),
      strings: const ArabicKnowledgeStrings(),
      repository: InMemoryKnowledgeRepository(stale),
      snapshot: stale,
      now: DateTime(2026, 12, 25, 10),
      newerVersionAvailable: true,
    )));
    await tester.pumpAndSettle();
    expect(find.textContaining('نسخة محفوظة قديمة'), findsNothing);
    expect(find.byType(MaterialBanner), findsOneWidget);
  });
}
