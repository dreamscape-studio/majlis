// I-07 slice 4 unit tests: pagination guard + stale-cache policy.
// Pure Dart logic, no widget tree. Owner: DreamScape Muse 8 (G1/8),
// assignment Leader seq 8652.
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/knowledge/knowledge.dart';

KnowledgeSnapshot snapAt(DateTime fetchedAt, {bool fromCache = false}) =>
    KnowledgeSnapshot(
      items: const [],
      usedBytes: 0,
      totalBytes: 200 * 1024 * 1024,
      fetchedAt: fetchedAt,
      fromCache: fromCache,
    );

void main() {
  group('pagination guard', () {
    test('pagination: first page of a large list, hasMore, showing', () {
      final guard = KnowledgePaginationGuard(total: 120);
      expect(KnowledgePaginationGuard.defaultPageSize, 50);
      expect(guard.pageSize, 50);
      expect(guard.visibleCount, 50);
      expect(guard.totalCount, 120);
      expect(guard.hasMore, isTrue);
      expect(guard.remainingCount, 70);
      expect(guard.visibleSlice(List.generate(120, (i) => i)).length, 50);
    });

    test('pagination: loadMore grows by a page and caps at total', () {
      final guard = KnowledgePaginationGuard(total: 120);
      expect(guard.loadMore(), isTrue);
      expect(guard.visibleCount, 100);
      expect(guard.hasMore, isTrue);
      expect(guard.loadMore(), isTrue);
      // Capped at the total, never beyond it.
      expect(guard.visibleCount, 120);
      expect(guard.hasMore, isFalse);
      expect(guard.remainingCount, 0);
    });

    test('pagination: loadMore at the end is a no-op', () {
      final guard = KnowledgePaginationGuard(pageSize: 3, total: 7);
      guard.loadMore();
      guard.loadMore();
      expect(guard.visibleCount, 7);
      expect(guard.loadMore(), isFalse);
      expect(guard.visibleCount, 7);
    });

    test('pagination: reset returns to the first page', () {
      final guard = KnowledgePaginationGuard(pageSize: 3, total: 7);
      guard.loadMore();
      expect(guard.visibleCount, 6);
      guard.reset();
      expect(guard.visibleCount, 3);
      expect(guard.hasMore, isTrue);
      // Reset can sync a new total in the same step (new query).
      guard.loadMore();
      guard.reset(total: 2);
      expect(guard.visibleCount, 2);
      expect(guard.hasMore, isFalse);
    });

    test('pagination: shrinking total clamps the window', () {
      final guard = KnowledgePaginationGuard(total: 120);
      guard.loadMore();
      guard.loadMore();
      expect(guard.visibleCount, 120);
      guard.updateTotal(80);
      expect(guard.visibleCount, 80);
      expect(guard.hasMore, isFalse);
      guard.updateTotal(30);
      // Clamped to the total, but a regrowth shows a full page.
      expect(guard.visibleCount, 30);
      guard.updateTotal(90);
      expect(guard.visibleCount, 50);
      expect(guard.hasMore, isTrue);
    });

    test('pagination: zero and smaller-than-page totals', () {
      final empty = KnowledgePaginationGuard();
      expect(empty.visibleCount, 0);
      expect(empty.hasMore, isFalse);
      expect(empty.loadMore(), isFalse);
      expect(empty.visibleSlice(const <int>[]), isEmpty);
      final small = KnowledgePaginationGuard(total: 30);
      expect(small.visibleCount, 30);
      expect(small.hasMore, isFalse);
      // Growing from empty still starts at the first page.
      empty.updateTotal(120);
      expect(empty.visibleCount, 50);
    });
  });

  group('stale cache policy', () {
    final now = DateTime(2026, 12, 25, 10);
    const policy = KnowledgeCachePolicy();

    test('stale: old cached copy is stale, fresh cache is not', () {
      expect(
          policy.isStale(
              snapAt(now.subtract(const Duration(hours: 1)),
                  fromCache: true),
              now: now),
          isTrue);
      expect(
          policy.isStale(
              snapAt(now.subtract(const Duration(minutes: 5)),
                  fromCache: true),
              now: now),
          isFalse);
    });

    test('stale: exactly at the threshold is not stale yet', () {
      final atThreshold = snapAt(
          now.subtract(KnowledgeCachePolicy.defaultStaleAfter),
          fromCache: true);
      expect(KnowledgeCachePolicy.defaultStaleAfter,
          const Duration(minutes: 15));
      expect(policy.isStale(atThreshold, now: now), isFalse);
      final justPast = snapAt(
          now.subtract(
              KnowledgeCachePolicy.defaultStaleAfter +
                  const Duration(seconds: 1)),
          fromCache: true);
      expect(policy.isStale(justPast, now: now), isTrue);
    });

    test('stale: future fetchedAt (clock skew) is not stale', () {
      expect(
          policy.isStale(
              snapAt(now.add(const Duration(hours: 2)), fromCache: true),
              now: now),
          isFalse);
    });

    test('stale: non-cache snapshot is never stale', () {
      expect(
          policy.isStale(
              snapAt(now.subtract(const Duration(days: 3)),
                  fromCache: false),
              now: now),
          isFalse);
    });

    test('stale: injectable clock and custom threshold', () {
      final pinned = KnowledgeCachePolicy(
        staleAfter: const Duration(minutes: 30),
        clock: () => now,
      );
      // No per-call now: the injected clock decides.
      expect(
          pinned.isStale(snapAt(now.subtract(const Duration(minutes: 20)),
              fromCache: true)),
          isFalse);
      expect(
          pinned.isStale(snapAt(now.subtract(const Duration(minutes: 31)),
              fromCache: true)),
          isTrue);
      expect(
          pinned.cacheAge(
              snapAt(now.subtract(const Duration(minutes: 31)),
                  fromCache: true)),
          const Duration(minutes: 31));
    });
  });

  group('slice 5 view-state preservation', () {
    test('pagination: restoreVisibleCount reopens the revealed window', () {
      final guard = KnowledgePaginationGuard(pageSize: 3, total: 7);
      guard.loadMore();
      expect(guard.visibleCount, 6);
      guard.reset();
      expect(guard.visibleCount, 3);
      guard.restoreVisibleCount(6);
      expect(guard.visibleCount, 6);
      expect(guard.hasMore, isTrue);
    });

    test('pagination: restoreVisibleCount clamps to total and one page', () {
      final guard = KnowledgePaginationGuard(pageSize: 3, total: 7);
      guard.restoreVisibleCount(99);
      expect(guard.visibleCount, 7);
      expect(guard.hasMore, isFalse);
      guard.restoreVisibleCount(1);
      expect(guard.visibleCount, 3);
      guard.restoreVisibleCount(0);
      expect(guard.visibleCount, 3);
    });

    test('list view state: value equality over all five fields', () {
      const a = KnowledgeListViewState(
        query: 'item',
        filter: KnowledgeFilter.status,
        sort: KnowledgeSort.name,
        visibleCount: 6,
        scrollOffset: 240,
      );
      const b = KnowledgeListViewState(
        query: 'item',
        filter: KnowledgeFilter.status,
        sort: KnowledgeSort.name,
        visibleCount: 6,
        scrollOffset: 240,
      );
      const c = KnowledgeListViewState(
        query: 'item',
        filter: KnowledgeFilter.all,
        sort: KnowledgeSort.name,
        visibleCount: 6,
        scrollOffset: 240,
      );
      expect(a, b);
      expect(a.hashCode, b.hashCode);
      expect(a == c, isFalse);
    });
  });
}
