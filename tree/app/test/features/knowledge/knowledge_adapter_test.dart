// I-07 slice 2 adapter tests: list/detail/search contract, fake
// behaviour, and controller loading/empty/error phases.
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/knowledge/knowledge.dart';

KnowledgeItem item(String id, String name,
        {bool canOpen = true, bool isMine = false, int size = 100}) =>
    KnowledgeItem(
      id: id,
      name: name,
      kind: KnowledgeKind.document,
      owner: 'DreamScape Muse 8',
      sizeBytes: size,
      addedAt: DateTime(2026, 12, 24, 20),
      canOpen: canOpen,
      isMine: isMine,
      previewText: 'preview of $name',
      hash: 'abc123',
      url: Uri.parse('https://example.com/$id'),
    );

KnowledgeSnapshot snap(List<KnowledgeItem> items) => KnowledgeSnapshot(
      items: items,
      usedBytes: 1024,
      totalBytes: 200 * 1024 * 1024,
      fetchedAt: DateTime(2026, 12, 24, 22),
    );

void main() {
  test('adapter listItems returns snapshot and counts calls', () async {
    final fake = FakeKnowledgeRepositoryAdapter(
        snap([item('a', 'a.md'), item('b', 'b.md')]));
    final result = await fake.listItems();
    expect(result.items.length, 2);
    expect(fake.listCalls, 1);
    // Same fake stands in for the slice-1 repository boundary.
    expect((await fake.load()).items.length, 2);
  });

  test('adapter itemDetail: found, unknown is null, locked is stripped',
      () async {
    final fake = FakeKnowledgeRepositoryAdapter(snap([
      item('a', 'a.md'),
      item('secret', 'secret.md', canOpen: false),
    ]));
    expect((await fake.itemDetail('a'))?.name, 'a.md');
    expect(await fake.itemDetail('missing'), isNull);
    final locked = await fake.itemDetail('secret');
    expect(locked?.canOpen, isFalse);
    expect(locked?.previewText, isNull);
    expect(locked?.url, isNull);
    expect(locked?.hash, isNull);
    expect(fake.detailCalls, 3);
  });

  test('adapter searchItems: task number, filter, sort, empty query',
      () async {
    final fake = FakeKnowledgeRepositoryAdapter(snap([
      item('1', 'I14-MUSE8-KNOWLEDGE-FILES-UX.md', size: 300),
      item('2', 'MUSE8-STATUS.md', isMine: true, size: 100),
      item('3', 'notes.md', size: 200),
    ]));
    final byTask = await fake.searchItems('I-14');
    expect(byTask.map((i) => i.id), ['1']);
    final mine = await fake.searchItems('',
        filter: KnowledgeFilter.mine);
    expect(mine.map((i) => i.id), ['2']);
    final largest = await fake.searchItems('',
        sort: KnowledgeSort.largest);
    expect(largest.map((i) => i.id), ['1', '3', '2']);
    expect(fake.lastQuery, '');
    expect(fake.searchCalls, 3);
  });

  test('controller phases: loading -> ready, search -> empty', () async {
    final fake = FakeKnowledgeRepositoryAdapter(
        snap([item('a', 'a.md')]),
        latency: const Duration(milliseconds: 10));
    final controller = KnowledgeAdapterController(fake);
    addTearDown(controller.dispose);
    final phases = <KnowledgeAdapterPhase>[];
    controller.addListener(() => phases.add(controller.phase));
    await controller.load();
    expect(controller.phase, KnowledgeAdapterPhase.ready);
    expect(controller.items.length, 1);
    fake.latency = Duration.zero;
    await controller.search('zzz-no-match');
    expect(controller.phase, KnowledgeAdapterPhase.empty);
    expect(controller.items, isEmpty);
    expect(phases, contains(KnowledgeAdapterPhase.loading));
  });

  test('controller error keeps items, retry succeeds after one-shot failure',
      () async {
    final fake = FakeKnowledgeRepositoryAdapter(snap([item('a', 'a.md')]));
    final controller = KnowledgeAdapterController(fake);
    addTearDown(controller.dispose);
    await controller.load();
    expect(controller.phase, KnowledgeAdapterPhase.ready);
    fake.nextFailure =
        const KnowledgeLoadException('تعذر الاتصال بالخادم');
    await controller.search('a');
    expect(controller.phase, KnowledgeAdapterPhase.error);
    expect(controller.error?.message, 'تعذر الاتصال بالخادم');
    expect(controller.items.length, 1); // previous items kept
    await controller.retry();
    expect(controller.phase, KnowledgeAdapterPhase.ready);
    expect(controller.error, isNull);
  });

  test('controller drops stale search responses', () async {
    final fake = FakeKnowledgeRepositoryAdapter(snap([
      item('1', 'alpha.md'),
      item('2', 'beta.md'),
    ]), latency: const Duration(milliseconds: 50));
    final controller = KnowledgeAdapterController(fake);
    addTearDown(controller.dispose);
    final slow = controller.search('alpha');
    fake.latency = Duration.zero;
    final fast = controller.search('beta');
    await Future.wait([slow, fast]);
    expect(controller.query, 'beta');
    expect(controller.items.map((i) => i.id), ['2']);
  });

  test('controller R1: failed first load derives items from cached',
      () async {
    final cached = snap([item('a', 'a.md'), item('b', 'b.md')]);
    final fake = FakeKnowledgeRepositoryAdapter(snap([]),
        nextFailure:
            KnowledgeLoadException('تعذر الاتصال بالخادم', cached: cached));
    final controller = KnowledgeAdapterController(fake);
    addTearDown(controller.dispose);
    expect(await controller.load(), isFalse);
    expect(controller.phase, KnowledgeAdapterPhase.error);
    expect(controller.snapshot, cached);
    // Items come from the cached snapshot, not an empty filter state.
    expect(controller.items.map((i) => i.id), ['a', 'b']);
  });

  test('controller R1: search error derives cached items for the query',
      () async {
    final fake = FakeKnowledgeRepositoryAdapter(snap([
      item('1', 'alpha.md'),
      item('2', 'beta.md'),
    ]));
    final controller = KnowledgeAdapterController(fake);
    addTearDown(controller.dispose);
    await controller.load();
    final cached = snap([
      item('1', 'alpha.md'),
      item('2', 'beta.md'),
      item('3', 'alphabet.md', isMine: true),
    ]);
    fake.nextFailure =
        KnowledgeLoadException('تعذر الاتصال بالخادم', cached: cached);
    final published = await controller.search('alpha',
        nextFilter: KnowledgeFilter.mine);
    expect(published, isFalse);
    expect(controller.phase, KnowledgeAdapterPhase.error);
    expect(controller.snapshot, cached);
    // Same query+filter applied to the cached snapshot the banner times.
    expect(controller.items.map((i) => i.id), ['3']);
  });

  test('controller R2: search reports published only on newest success',
      () async {
    final fake = FakeKnowledgeRepositoryAdapter(snap([
      item('1', 'alpha.md'),
      item('2', 'beta.md'),
    ]), latency: const Duration(milliseconds: 50));
    final controller = KnowledgeAdapterController(fake);
    addTearDown(controller.dispose);
    final slow = controller.search('alpha');
    fake.latency = Duration.zero;
    final fast = controller.search('beta');
    expect(await fast, isTrue); // newest success publishes
    expect(await slow, isFalse); // superseded: no count announcement
    fake.nextFailure =
        const KnowledgeLoadException('تعذر الاتصال بالخادم');
    expect(await controller.search('beta'), isFalse); // error: no announce
    expect(await controller.retry(), isTrue);
  });

  test('controller detail passes through adapter contract', () async {
    final fake = FakeKnowledgeRepositoryAdapter(snap([item('a', 'a.md')]));
    final controller = KnowledgeAdapterController(fake);
    addTearDown(controller.dispose);
    expect((await controller.detail('a'))?.id, 'a');
    expect(await controller.detail('nope'), isNull);
  });
  test('search/filter state: load keeps filter+sort, retry keeps query',
      () async {
    final fake = FakeKnowledgeRepositoryAdapter(snap([
      item('1', 'alpha.md', isMine: true, size: 100),
      item('2', 'alphabet.md', isMine: true, size: 300),
      item('3', 'alpha-other.md', size: 200),
    ]));
    final controller = KnowledgeAdapterController(fake);
    addTearDown(controller.dispose);
    await controller.search('alpha',
        nextFilter: KnowledgeFilter.mine, nextSort: KnowledgeSort.largest);
    expect(controller.items.map((i) => i.id), ['2', '1']);
    // A plain load clears the query but keeps filter and sort state.
    await controller.load();
    expect(controller.query, '');
    expect(controller.filter, KnowledgeFilter.mine);
    expect(controller.sort, KnowledgeSort.largest);
    expect(controller.items.map((i) => i.id), ['2', '1']);
    // Clearing the query through search keeps the same filter/sort.
    await controller.search('alpha');
    fake.nextFailure =
        const KnowledgeLoadException('تعذر الاتصال بالخادم');
    expect(await controller.search('alpha'), isFalse);
    expect(controller.query, 'alpha');
    expect(await controller.retry(), isTrue);
    expect(fake.lastQuery, 'alpha');
    expect(controller.items.map((i) => i.id), ['2', '1']);
  });

  test('detail controller: seed, ready, notFound, error keeps seed',
      () async {
    final seed = item('a', 'a.md');
    final fake = FakeKnowledgeRepositoryAdapter(snap([seed]),
        latency: const Duration(milliseconds: 10));
    final controller = KnowledgeDetailController(fake, seed: seed);
    addTearDown(controller.dispose);
    final loading = controller.load();
    expect(controller.phase, KnowledgeDetailPhase.loading);
    expect(controller.item?.id, 'a'); // seed visible while loading
    expect(await loading, isTrue);
    expect(controller.phase, KnowledgeDetailPhase.ready);
    // Unknown id: adapter returns null, phase is notFound, item cleared.
    final missing = KnowledgeDetailController(fake, seed: item('zz', 'zz.md'));
    addTearDown(missing.dispose);
    fake.latency = Duration.zero;
    expect(await missing.load(), isTrue);
    expect(missing.phase, KnowledgeDetailPhase.notFound);
    expect(missing.item, isNull);
    // Failure keeps the seed under the error; retry recovers.
    fake.nextFailure =
        const KnowledgeLoadException('تعذر الاتصال بالخادم');
    expect(await controller.load(), isFalse);
    expect(controller.phase, KnowledgeDetailPhase.error);
    expect(controller.item?.id, 'a');
    expect(await controller.retry(), isTrue);
    expect(controller.phase, KnowledgeDetailPhase.ready);
    expect(controller.error, isNull);
  });

  test('detail controller: retry after notFound reaches ready', () async {
    final fake = FakeKnowledgeRepositoryAdapter(snap([]));
    final controller =
        KnowledgeDetailController(fake, seed: item('zz', 'zz.md'));
    addTearDown(controller.dispose);
    expect(await controller.load(), isTrue);
    expect(controller.phase, KnowledgeDetailPhase.notFound);
    expect(controller.item, isNull);
    // The item comes back; retry must refetch by the seed id even though
    // item was cleared by the notFound result (R1).
    fake.snapshot = snap([item('zz', 'zz.md')]);
    expect(await controller.retry(), isTrue);
    expect(controller.phase, KnowledgeDetailPhase.ready);
    expect(controller.item?.id, 'zz');
    expect(fake.detailCalls, 2);
  });

  test('detail controller: newer copy waits for applyNewerVersion',
      () async {
    final seed = KnowledgeItem(
      id: 'a', name: 'a.md', kind: KnowledgeKind.document,
      owner: 'DreamScape Muse 8', sizeBytes: 100,
      addedAt: DateTime(2026, 12, 24, 20),
      replacedAt: DateTime(2026, 12, 24, 21),
      hash: 'old-hash', previewText: 'old preview',
    );
    final newer = KnowledgeItem(
      id: 'a', name: 'a.md', kind: KnowledgeKind.document,
      owner: 'DreamScape Muse 8', sizeBytes: 120,
      addedAt: DateTime(2026, 12, 24, 20),
      replacedAt: DateTime(2026, 12, 24, 22),
      hash: 'new-hash', previewText: 'new preview',
    );
    final fake = FakeKnowledgeRepositoryAdapter(snap([newer]));
    final controller = KnowledgeDetailController(fake, seed: seed);
    addTearDown(controller.dispose);
    expect(await controller.load(), isTrue);
    // Held back: seed still shown, banner flag raised.
    expect(controller.newerVersionAvailable, isTrue);
    expect(controller.item?.previewText, 'old preview');
    controller.applyNewerVersion();
    expect(controller.newerVersionAvailable, isFalse);
    expect(controller.item?.previewText, 'new preview');
  });
}

