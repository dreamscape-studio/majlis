// I-07 slice 2 + slice 3: knowledge repository adapter interface (list / detail /
// search), a fake for tests and previews, and a controller that exposes
// loading / empty / error phases to the UI. Owner: DreamScape Muse 8
// (G1/8), assignments Leader seq 8299 / seq 8504, cards seq 8303 / x5pSWEGLIzOVXg5J.
// The real Pachat-backed adapter is wired at Leader integration (I-00);
// this slice ships no network, account, or credential access, and no
// delete/archive/rename/replace/upload-start action.
import 'package:flutter/foundation.dart';

import 'knowledge_models.dart';
import 'knowledge_repository.dart';
import 'knowledge_search.dart';

/// Adapter boundary between the knowledge UI and any backing store.
///
/// Contract for every implementation:
/// - Failures are [KnowledgeLoadException] with a human-readable message,
///   never a raw code; a cached snapshot may ride along for the banner.
/// - [itemDetail] returns null for an unknown id (not an exception), and
///   for an item the reader may not open it returns the item with
///   `canOpen == false` and no preview text, URL, or hash, so no content
///   leaks through the detail path.
/// - [searchItems] applies the same normalisation as the local search
///   (exact tier before folded, task numbers hyphen-insensitively) and
///   honours [filter] and [sort]; an empty query returns everything the
///   filter passes, in sort order.
abstract class KnowledgeRepositoryAdapter {
  /// Full list snapshot (items + usage + fetch time) for the list screen.
  Future<KnowledgeSnapshot> listItems();

  /// One item by id for the detail screen; null when unknown.
  Future<KnowledgeItem?> itemDetail(String itemId);

  /// Search by name / owner / id / task number, filtered and sorted.
  Future<List<KnowledgeItem>> searchItems(
    String query, {
    KnowledgeFilter filter = KnowledgeFilter.all,
    KnowledgeSort sort = KnowledgeSort.newest,
  });
}

/// In-memory fake adapter for tests and previews. Also implements
/// [KnowledgeRepository], so it can stand in for the slice-1 repository
/// anywhere the screens take one. Latency and one-shot failures are
/// injectable so loading and error states are testable deterministically.
class FakeKnowledgeRepositoryAdapter
    implements KnowledgeRepositoryAdapter, KnowledgeRepository {
  FakeKnowledgeRepositoryAdapter(
    this.snapshot, {
    this.latency = Duration.zero,
    this.nextFailure,
  });

  KnowledgeSnapshot snapshot;

  /// Artificial delay applied to every call (zero in most tests).
  Duration latency;

  /// When set, the next call (any of list/detail/search/load) throws it
  /// once and clears it, so a retry after an error succeeds.
  KnowledgeLoadException? nextFailure;

  int listCalls = 0;
  int detailCalls = 0;
  int searchCalls = 0;
  String? lastQuery;

  Future<void> _gate() async {
    if (latency > Duration.zero) await Future<void>.delayed(latency);
    final failure = nextFailure;
    if (failure != null) {
      nextFailure = null;
      throw failure;
    }
  }

  @override
  Future<KnowledgeSnapshot> listItems() async {
    listCalls++;
    await _gate();
    return snapshot;
  }

  @override
  Future<KnowledgeItem?> itemDetail(String itemId) async {
    detailCalls++;
    await _gate();
    for (final item in snapshot.items) {
      if (item.id != itemId) continue;
      if (item.canOpen) return item;
      // No-permission: strip anything that could leak content.
      return KnowledgeItem(
        id: item.id,
        name: item.name,
        kind: item.kind,
        owner: item.owner,
        sizeBytes: item.sizeBytes,
        addedAt: item.addedAt,
        taskNumber: item.taskNumber,
        replacedAt: item.replacedAt,
        canOpen: false,
        isMine: item.isMine,
      );
    }
    return null;
  }

  @override
  Future<List<KnowledgeItem>> searchItems(
    String query, {
    KnowledgeFilter filter = KnowledgeFilter.all,
    KnowledgeSort sort = KnowledgeSort.newest,
  }) async {
    searchCalls++;
    lastQuery = query;
    await _gate();
    return applyQuery(snapshot.items, query: query, filter: filter, sort: sort);
  }

  // KnowledgeRepository (slice-1 boundary) over the same snapshot.
  @override
  Future<KnowledgeSnapshot> load() => listItems();

  @override
  Future<KnowledgeSnapshot> refresh() => listItems();

  void _drop(String itemId) {
    snapshot = KnowledgeSnapshot(
      items: [for (final i in snapshot.items) if (i.id != itemId) i],
      usedBytes: snapshot.usedBytes,
      totalBytes: snapshot.totalBytes,
      fetchedAt: snapshot.fetchedAt,
      fromCache: snapshot.fromCache,
    );
  }

  @override
  Future<void> cancelLocalUpload(String itemId) async => _drop(itemId);

  @override
  Future<void> retryLocalUpload(String itemId) async {}

  @override
  Future<void> removeLocalItem(String itemId) async => _drop(itemId);
}

/// UI phase for adapter-backed list/search. `empty` means the last
/// completed call returned no items (empty list or no search results);
/// the screen distinguishes the two by whether a query is active.
enum KnowledgeAdapterPhase { idle, loading, ready, empty, error }

/// Drives an adapter and publishes loading / empty / error / ready
/// phases for the list UI. Stale responses are dropped: only the most
/// recent call may publish, so a slow earlier search never overwrites a
/// newer one. A failed call keeps the previous items (and any cached
/// snapshot the exception carries) so the UI can banner over stale data
/// instead of blanking.
class KnowledgeAdapterController extends ChangeNotifier {
  KnowledgeAdapterController(this.adapter);

  final KnowledgeRepositoryAdapter adapter;

  KnowledgeAdapterPhase phase = KnowledgeAdapterPhase.idle;
  KnowledgeSnapshot? snapshot;
  List<KnowledgeItem> items = const [];
  KnowledgeLoadException? error;
  String query = '';
  KnowledgeFilter filter = KnowledgeFilter.all;
  KnowledgeSort sort = KnowledgeSort.newest;

  int _token = 0;
  bool _disposed = false;

  bool get isLoading => phase == KnowledgeAdapterPhase.loading;
  bool get hasError => phase == KnowledgeAdapterPhase.error;

  void _publish(KnowledgeAdapterPhase next) {
    phase = next;
    if (!_disposed) notifyListeners();
  }

  /// Returns true only when this call published a successful result
  /// (not superseded, no error), so callers announce counts only then.
  Future<bool> load() async {
    final token = ++_token;
    query = '';
    _publish(KnowledgeAdapterPhase.loading);
    try {
      final snap = await adapter.listItems();
      if (token != _token) return false; // superseded
      snapshot = snap;
      items = applyQuery(snap.items, query: '', filter: filter, sort: sort);
      error = null;
      _publish(items.isEmpty
          ? KnowledgeAdapterPhase.empty
          : KnowledgeAdapterPhase.ready);
      return true;
    } on KnowledgeLoadException catch (e) {
      if (token != _token) return false;
      _publishError(e);
      return false;
    }
  }

  /// Error state (review R1): when the exception carries a cached
  /// snapshot, derive the visible items from that snapshot with the
  /// current query/filter/sort, so the banner's cached time always
  /// matches the items under it — including a failed first load,
  /// where items would otherwise stay empty. Without a cached
  /// snapshot the previous items stay as they are.
  void _publishError(KnowledgeLoadException e) {
    error = e;
    final cached = e.cached;
    if (cached != null) {
      snapshot = cached;
      items = applyQuery(cached.items, query: query, filter: filter, sort: sort);
    }
    _publish(KnowledgeAdapterPhase.error);
  }

  /// Returns true only when this search published a successful result
  /// (review R2): a failed or superseded search returns false and the
  /// caller must not announce a result count for it.
  Future<bool> search(
    String nextQuery, {
    KnowledgeFilter? nextFilter,
    KnowledgeSort? nextSort,
  }) async {
    final token = ++_token;
    query = nextQuery;
    if (nextFilter != null) filter = nextFilter;
    if (nextSort != null) sort = nextSort;
    _publish(KnowledgeAdapterPhase.loading);
    try {
      final results =
          await adapter.searchItems(query, filter: filter, sort: sort);
      if (token != _token) return false; // superseded
      items = results;
      error = null;
      _publish(results.isEmpty
          ? KnowledgeAdapterPhase.empty
          : KnowledgeAdapterPhase.ready);
      return true;
    } on KnowledgeLoadException catch (e) {
      if (token != _token) return false;
      _publishError(e);
      return false;
    }
  }

  /// Re-run whichever call produced the current state (error retry).
  Future<bool> retry() => query.isEmpty ? load() : search(query);

  /// Detail fetch through the adapter; null means unknown id. Errors
  /// propagate as [KnowledgeLoadException] for the caller to surface.
  Future<KnowledgeItem?> detail(String itemId) => adapter.itemDetail(itemId);

  @override
  void dispose() {
    _disposed = true;
    _token++; // drop any in-flight response
    super.dispose();
  }
}

/// UI phase for the adapter-backed detail screen (slice 3). `notFound`
/// means the adapter returned null for the id; `error` keeps the seed
/// item visible under a retry banner.
enum KnowledgeDetailPhase { idle, loading, ready, notFound, error }

/// Drives [KnowledgeRepositoryAdapter.itemDetail] for one item and
/// publishes loading / ready / notFound / error phases. The list row's
/// item rides along as the seed so the screen is never blank while the
/// detail fetch runs; a fetched copy that is newer than the seed
/// (later `replacedAt`, or a different hash) is held back behind
/// [newerVersionAvailable] until [applyNewerVersion], so content never
/// swaps silently under the reader. Stale responses are dropped by
/// token, exactly like the list controller.
class KnowledgeDetailController extends ChangeNotifier {
  KnowledgeDetailController(this.adapter, {required KnowledgeItem seed})
      : item = seed,
        itemId = seed.id;

  final KnowledgeRepositoryAdapter adapter;

  /// Seed item id, kept independently of [item]: a notFound result clears
  /// [item], and retry must still know which id to fetch again (R1).
  final String itemId;

  KnowledgeDetailPhase phase = KnowledgeDetailPhase.idle;

  /// Item currently shown: the seed first, then the fetched copy.
  KnowledgeItem? item;
  KnowledgeLoadException? error;

  KnowledgeItem? _pendingNewer;
  int _token = 0;
  bool _disposed = false;

  bool get isLoading => phase == KnowledgeDetailPhase.loading;
  bool get newerVersionAvailable => _pendingNewer != null;

  void _publish(KnowledgeDetailPhase next) {
    phase = next;
    if (!_disposed) notifyListeners();
  }

  bool _isNewer(KnowledgeItem fetched, KnowledgeItem shown) {
    final fetchedAt = fetched.replacedAt;
    final shownAt = shown.replacedAt;
    if (fetchedAt != null && (shownAt == null || fetchedAt.isAfter(shownAt))) {
      return true;
    }
    return fetched.hash != null &&
        shown.hash != null &&
        fetched.hash != shown.hash;
  }

  /// Fetch (or refetch) the detail. Returns true only when this call
  /// published its result (not superseded, no error).
  Future<bool> load() async {
    final token = ++_token;
    _publish(KnowledgeDetailPhase.loading);
    try {
      final fetched = await adapter.itemDetail(itemId);
      if (token != _token) return false; // superseded
      error = null;
      if (fetched == null) {
        item = null;
        _pendingNewer = null;
        _publish(KnowledgeDetailPhase.notFound);
        return true;
      }
      final shown = item;
      if (shown != null && _isNewer(fetched, shown)) {
        _pendingNewer = fetched;
      } else {
        item = fetched;
        _pendingNewer = null;
      }
      _publish(KnowledgeDetailPhase.ready);
      return true;
    } on KnowledgeLoadException catch (e) {
      if (token != _token) return false;
      error = e;
      _publish(KnowledgeDetailPhase.error);
      return false;
    }
  }

  Future<bool> retry() => load();

  /// Swap in the held-back newer copy (detail banner's Reload action).
  void applyNewerVersion() {
    final pending = _pendingNewer;
    if (pending == null) return;
    item = pending;
    _pendingNewer = null;
    _publish(KnowledgeDetailPhase.ready);
  }

  @override
  void dispose() {
    _disposed = true;
    _token++; // drop any in-flight response
    super.dispose();
  }
}
