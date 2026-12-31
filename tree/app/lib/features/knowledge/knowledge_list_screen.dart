import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/scheduler.dart';
import 'package:flutter/semantics.dart';

import 'knowledge_cache_policy.dart';
import 'knowledge_detail_screen.dart';
import 'knowledge_list_state.dart';
import 'knowledge_models.dart';
import 'knowledge_pagination.dart';
import 'knowledge_repository.dart';
import 'knowledge_repository_adapter.dart';
import 'knowledge_search.dart';
import 'knowledge_strings.dart';
import 'knowledge_theme.dart';

/// Public channel for background changes (review R3): the app shell
/// holds one controller and calls [notifyBackgroundChange] when new
/// items arrive behind the reader; the list shows its updates banner
/// instead of reordering silently. A [Stream] can be passed instead
/// via [KnowledgeListScreen.backgroundChanges].
class KnowledgeUpdatesController extends ChangeNotifier {
  void notifyBackgroundChange() => notifyListeners();
}

/// Knowledge list: search, filters, sort, ten spec states, pull refresh,
/// updates banner instead of reordering under the reader's finger.
class KnowledgeListScreen extends StatefulWidget {
  const KnowledgeListScreen({
    super.key,
    required this.repository,
    required this.strings,
    this.isOnline = true,
    this.now,
    this.updatesController,
    this.backgroundChanges,
    this.adapter,
    this.paginationPageSize = KnowledgePaginationGuard.defaultPageSize,
    this.cachePolicy = const KnowledgeCachePolicy(),
  });

  final KnowledgeRepository repository;
  final KnowledgeStrings strings;
  final bool isOnline;
  final DateTime? now;

  /// Shell-owned controller; call its notifyBackgroundChange() on a
  /// background change to raise the updates banner.
  final KnowledgeUpdatesController? updatesController;

  /// Alternative shell channel: any event raises the updates banner.
  final Stream<void>? backgroundChanges;

  /// Slice-2 adapter (list/detail/search). When given, loading, search,
  /// filter/sort go through it via
  /// [KnowledgeAdapterController] (loading/empty/error phases); when
  /// null, the slice-1 repository path is used unchanged.
  final KnowledgeRepositoryAdapter? adapter;

  /// Slice 4: rows revealed per page in a large list (default 50).
  /// Only the revealed slice is built; a load-more footer reveals
  /// the next page. Injectable so tests use a small page.
  final int paginationPageSize;

  /// Slice 4: when a cached snapshot counts as stale (default:
  /// from cache and older than 15 minutes). A stale copy gets its
  /// own banner with the cached time and a Refresh action, unless
  /// the cached-error/offline banner is already explaining it.
  final KnowledgeCachePolicy cachePolicy;

  @override
  State<KnowledgeListScreen> createState() => _KnowledgeListScreenState();
}

class _KnowledgeListScreenState extends State<KnowledgeListScreen> {
  final _searchController = TextEditingController();
  final _scrollController = ScrollController(); // position kept on return
  KnowledgeSnapshot? _legacySnapshot;
  KnowledgeLoadException? _legacyError;
  bool _legacyLoading = true;
  KnowledgeAdapterController? _adapterController;

  /// Slice 4 pagination window over the filtered items. Reset to
  /// the first page on query/filter/sort/snapshot change.
  late KnowledgePaginationGuard _pagination;

  // Slice 3 (_snapshot legacy-transient fix): while an adapter
  // controller exists its state is authoritative even when its
  // snapshot/error are still null — never fall back to the legacy
  // snapshot, or an adapter appearing after a legacy period would
  // show stale legacy items/usage under the adapter loading state.
  KnowledgeSnapshot? get _snapshot => _adapterController != null
      ? _adapterController!.snapshot
      : _legacySnapshot;
  KnowledgeLoadException? get _error => _adapterController != null
      ? _adapterController!.error
      : _legacyError;
  bool get _loading => _adapterController != null
      ? _adapterController!.isLoading
      : _legacyLoading;
  bool _updatesWaiting = false;
  String _query = '';
  KnowledgeFilter _filter = KnowledgeFilter.all;
  KnowledgeSort _sort = KnowledgeSort.newest;

  StreamSubscription<void>? _backgroundSub;

  KnowledgeStrings get s => widget.strings;
  DateTime get _now => widget.now ?? DateTime.now();

  @override
  void initState() {
    super.initState();
    widget.updatesController?.addListener(_onBackgroundChange);
    _backgroundSub = widget.backgroundChanges?.listen((_) {
      _onBackgroundChange();
    });
    _pagination =
        KnowledgePaginationGuard(pageSize: widget.paginationPageSize);
    if (widget.adapter != null) {
      _adapterController = KnowledgeAdapterController(widget.adapter!)
        ..addListener(_onAdapterChange);
    }
    _load();
  }

  @override
  void didUpdateWidget(KnowledgeListScreen oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.updatesController != widget.updatesController) {
      oldWidget.updatesController?.removeListener(_onBackgroundChange);
      widget.updatesController?.addListener(_onBackgroundChange);
    }
    if (oldWidget.backgroundChanges != widget.backgroundChanges) {
      _backgroundSub?.cancel();
      _backgroundSub = widget.backgroundChanges?.listen((_) {
        _onBackgroundChange();
      });
    }
    if (oldWidget.paginationPageSize != widget.paginationPageSize) {
      _pagination =
          KnowledgePaginationGuard(pageSize: widget.paginationPageSize);
    }
    // Review R3: a swapped adapter (or one becoming null) replaces the
    // controller and reloads; the old controller is disposed so its
    // in-flight response can never publish over the new adapter.
    if (oldWidget.adapter != widget.adapter) {
      _adapterController?.removeListener(_onAdapterChange);
      _adapterController?.dispose();
      _adapterController = widget.adapter == null
          ? null
          : (KnowledgeAdapterController(widget.adapter!)
            ..addListener(_onAdapterChange));
      // Drop legacy state on any adapter swap so neither direction
      // can resurrect a stale snapshot (slice-3 _snapshot fix).
      _legacyError = null;
      _legacySnapshot = null;
      _load();
    }
  }

  @override
  void dispose() {
    _adapterController?.removeListener(_onAdapterChange);
    _adapterController?.dispose();
    widget.updatesController?.removeListener(_onBackgroundChange);
    _backgroundSub?.cancel();
    _searchController.dispose();
    _scrollController.dispose();
    super.dispose();
  }

  String _formatTime(DateTime time) =>
      TimeOfDay.fromDateTime(time).format(context);

  void _onAdapterChange() {
    if (!mounted) return;
    // Controller may publish during initState/didUpdateWidget; defer
    // the rebuild past the current frame instead of setState in build.
    if (WidgetsBinding.instance.schedulerPhase == SchedulerPhase.idle) {
      setState(() {});
    } else {
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (mounted) setState(() {});
      });
    }
  }

  Future<void> _load() async {
    // Slice 4: a (re)load brings a new snapshot, so the pagination
    // window returns to the first page of the new result set.
    _pagination.reset();
    final controller = _adapterController;
    if (controller != null) {
      await controller.load();
      if (_query.isNotEmpty && mounted) {
        await controller.search(_query, nextFilter: _filter, nextSort: _sort);
      }
      return;
    }
    setState(() => _legacyLoading = true);
    try {
      final snap = await widget.repository.load();
      if (!mounted) return;
      setState(() {
        _legacySnapshot = snap;
        _legacyError = null;
        _legacyLoading = false;
      });
    } on KnowledgeLoadException catch (e) {
      if (!mounted) return;
      setState(() {
        _legacyError = e;
        _legacySnapshot = e.cached ?? _legacySnapshot;
        _legacyLoading = false;
      });
    }
  }

  /// Adapter search (slice 2): loading shows a progress bar, an empty
  /// result lands in the no-results/filter-empty state, and a failure
  /// keeps the previous items under the error banner.
  Future<void> _adapterSearch() async {
    final controller = _adapterController;
    if (controller == null) return;
    final published =
        await controller.search(_query, nextFilter: _filter, nextSort: _sort);
    // Review R2: announce the count only for the newest successful
    // search — never a stale count after an error or a superseded
    // search whose publication was dropped.
    if (!mounted || !published) return;
    _announceResultCount(controller.items.length);
  }

  /// Announce the result count honestly (slice 4): when the
  /// pagination guard hides rows behind the footer, say how many
  /// are showing of the total instead of implying all are visible.
  void _announceResultCount(int total) {
    _pagination.updateTotal(total);
    SemanticsService.announce(
        _pagination.hasMore
            ? s.showingCount(_pagination.visibleCount, total)
            : s.searchResultsCount(total),
        Directionality.of(context));
  }

  /// Footer action: reveal the next page and announce the new
  /// showing count. No fetch — the snapshot is already local.
  void _loadMore() {
    if (!_pagination.loadMore()) return;
    setState(() {});
    SemanticsService.announce(
        s.showingCount(_pagination.visibleCount, _pagination.totalCount),
        Directionality.of(context));
  }

  Future<void> _refresh() async {
    final before = _snapshot?.items.length ?? 0;
    await _load();
    final after = _snapshot?.items.length ?? 0;
    if (!mounted) return;
    final message = after == before ? s.noNew : s.updated(after);
    SemanticsService.announce(message, Directionality.of(context));
  }

  /// Background change arrived via the public controller/stream:
  /// show a banner, never reorder silently (spec section 3).
  void _onBackgroundChange() {
    if (mounted) setState(() => _updatesWaiting = true);
  }

  List<KnowledgeItem> get _visible =>
      _adapterController?.items ??
      applyQuery(
        _snapshot?.items ?? const [],
        query: _query,
        filter: _filter,
        sort: _sort,
      );

  @override
  Widget build(BuildContext context) {
    // O3-01: light surface over the app's dark theme left body text
    // at 1.17:1 contrast. Wrap the whole screen in a full light
    // theme (Builder so explicit styles read it) + ink default text.
    return Theme(
      data: ThemeData(
        brightness: Brightness.light,
        useMaterial3: true,
        colorScheme: const ColorScheme.light(
          primary: KnowledgeTokens.navy,
          surface: KnowledgeTokens.surface,
          onSurface: KnowledgeTokens.ink,
        ),
      ),
      child: Builder(
        builder: (context) => DefaultTextStyle.merge(
          style: const TextStyle(color: KnowledgeTokens.ink),
          child: _buildScaffold(context),
        ),
      ),
    );
  }

  Widget _buildScaffold(BuildContext context) {
    return Scaffold(
      backgroundColor: KnowledgeTokens.surface,
      appBar: AppBar(
        backgroundColor: KnowledgeTokens.navy,
        foregroundColor: Colors.white,
        title: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(s.title),
            if (_snapshot != null)
              Text(
                s.usage(s.formatSize(_snapshot!.usedBytes),
                    s.formatSize(_snapshot!.totalBytes)),
                style: const TextStyle(fontSize: 12),
              ),
          ],
        ),
        actions: [
          // O3 slice2 R9: non-gesture refresh (Switch Access
          // cannot pull-to-refresh); same path as the pull.
          IconButton(
            tooltip: s.refresh,
            icon: const Icon(Icons.refresh),
            onPressed: _refresh,
          ),
        ],
      ),
      body: Column(
        children: [
          // Error with a cached copy: reason + cached time, never a
          // silent stale list (spec section 5, review R3).
          if (_error != null && _snapshot != null)
            MaterialBanner(
              content: Semantics(
                liveRegion: true,
                child: Text(s.cachedError(
                    _error!.message, _formatTime(_snapshot!.fetchedAt))),
              ),
              actions: [
                TextButton(onPressed: _load, child: Text(s.retry)),
              ],
            )
          else if (!widget.isOnline && _snapshot != null)
            MaterialBanner(
              content: Semantics(
                liveRegion: true,
                child: Text(s.offline(_formatTime(_snapshot!.fetchedAt))),
              ),
              actions: [
                TextButton(onPressed: _load, child: Text(s.retry)),
              ],
            )
          // Slice 4 stale cache: only when neither the cached-error
          // nor the offline banner above is already explaining the
          // copy, so stale state is never bannered twice. Refresh
          // reloads through the same path as pull-to-refresh.
          else if (_snapshot != null &&
              widget.cachePolicy.isStale(_snapshot!, now: widget.now))
            MaterialBanner(
              leading: const Icon(Icons.schedule),
              content: Semantics(
                liveRegion: true,
                child: Text(s.staleCache(_formatTime(_snapshot!.fetchedAt))),
              ),
              actions: [
                TextButton(onPressed: _refresh, child: Text(s.refresh)),
              ],
            ),
          if (_updatesWaiting)
            MaterialBanner(
              content: Semantics(
                liveRegion: true,
                child: Text(s.updatesAvailable),
              ),
              actions: [
                TextButton(
                  onPressed: () {
                    setState(() => _updatesWaiting = false);
                    _refresh();
                  },
                  child: Text(s.view),
                ),
              ],
            ),
          Padding(
            padding: const EdgeInsets.all(12),
            child: TextField(
              controller: _searchController,
              decoration: InputDecoration(
                hintText: s.searchHint,
                prefixIcon: const Icon(Icons.search),
                suffixIcon: _query.isEmpty
                    ? null
                    : IconButton(
                        tooltip: s.clearSearch,
                        icon: const Icon(Icons.clear),
                        onPressed: () {
                          _searchController.clear();
                          setState(() {
                            _query = '';
                            _pagination.reset();
                          });
                          _adapterSearch();
                        },
                      ),
                border: const OutlineInputBorder(),
              ),
              onChanged: (value) {
                // Slice 4: a new query is a new result set — back
                // to the first page before announcing its count.
                setState(() {
                  _query = value;
                  _pagination.reset();
                });
                if (_adapterController != null) {
                  _adapterSearch();
                  return;
                }
                _announceResultCount(_visible.length);
              },
            ),
          ),
          _filterBar(),
          if (_adapterController != null &&
              _loading &&
              _snapshot != null)
            LinearProgressIndicator(minHeight: 2, semanticsLabel: s.loading),
          Expanded(child: _body()),
        ],
      ),
    );
  }

  Widget _filterBar() {
    final labels = <KnowledgeFilter, String>{
      KnowledgeFilter.all: s.filterAll,
      KnowledgeFilter.mine: s.filterMine,
      KnowledgeFilter.status: s.filterStatus,
      KnowledgeFilter.deliveries: s.filterDeliveries,
      KnowledgeFilter.images: s.filterImages,
      KnowledgeFilter.linksNotes: s.filterLinksNotes,
    };
    return SizedBox(
      height: KnowledgeTokens.minTouchTarget,
      child: Row(
        children: [
          Expanded(
            child: ListView(
              scrollDirection: Axis.horizontal,
              padding: const EdgeInsets.symmetric(horizontal: 12),
              children: [
                for (final entry in labels.entries)
                  Padding(
                    padding:
                        const EdgeInsetsDirectional.only(end: KnowledgeTokens.actionGap),
                    child: ChoiceChip(
                      label: Text(entry.value),
                      selected: _filter == entry.key,
                      onSelected: (_) {
                        setState(() {
                          _filter = entry.key;
                          _pagination.reset();
                        });
                        _adapterSearch();
                      },
                    ),
                  ),
              ],
            ),
          ),
          PopupMenuButton<KnowledgeSort>(
            tooltip: s.sortBy,
            initialValue: _sort,
            onSelected: (value) {
              setState(() {
                _sort = value;
                _pagination.reset();
              });
              _adapterSearch();
            },
            itemBuilder: (_) => [
              PopupMenuItem(value: KnowledgeSort.newest, child: Text(s.sortNewest)),
              PopupMenuItem(value: KnowledgeSort.name, child: Text(s.sortName)),
              PopupMenuItem(value: KnowledgeSort.largest, child: Text(s.sortLargest)),
              PopupMenuItem(value: KnowledgeSort.oldest, child: Text(s.sortOldest)),
            ],
            icon: const Icon(Icons.sort),
          ),
        ],
      ),
    );
  }

  Widget _body() {
    if (_loading && _snapshot == null) {
      return Semantics(
        liveRegion: true,
        label: s.loading,
        // O3-05: skeleton rows are visual only; without this they are
        // 6 empty TalkBack stops after the loading announcement.
        child: ExcludeSemantics(
          child: ListView.builder(
          itemCount: 6,
          itemBuilder: (_, __) => const ListTile(
            leading: SizedBox(width: 40, height: 40, child: ColoredBox(color: Colors.black12)),
            title: SizedBox(height: 14, child: ColoredBox(color: Colors.black12)),
            subtitle: SizedBox(height: 12, child: ColoredBox(color: Colors.black12)),
          ),
          ),
        ),
      );
    }
    if (_error != null && _snapshot == null) {
      return Semantics(
        liveRegion: true,
        child: _stateMessage(Icons.cloud_off, _error!.message, s.retry, _load),
      );
    }
    final items = _visible;
    if ((_snapshot?.items.isEmpty ?? true)) {
      return _stateMessage(Icons.folder_open, s.empty, s.refresh, _refresh);
    }
    if (items.isEmpty && _query.isNotEmpty) {
      return _stateMessage(Icons.search_off, s.noResults(_query), s.clearSearch,
          () {
        _searchController.clear();
        setState(() {
          _query = '';
          _pagination.reset();
        });
        _adapterSearch();
      });
    }
    if (items.isEmpty) {
      return _stateMessage(Icons.filter_alt_off, s.filterEmpty, s.showAll, () {
        setState(() {
          _filter = KnowledgeFilter.all;
          _query = '';
          _pagination.reset();
          _searchController.clear();
        });
        _adapterSearch();
      });
    }
    // Slice 4: build only the revealed page(s). ListView.builder
    // virtualizes within the slice, and the guard caps the slice
    // itself, so a huge snapshot never builds a huge tree. The
    // guard sync is idempotent and also clamps when the total
    // shrank under an expanded window. Adapter and legacy items
    // both arrive here as [items], so both paths are guarded.
    _pagination.updateTotal(items.length);
    final visible = _pagination.visibleSlice(items);
    return RefreshIndicator(
      onRefresh: _refresh,
      child: ListView.builder(
        controller: _scrollController,
        itemCount: visible.length + (_pagination.hasMore ? 1 : 0),
        itemBuilder: (context, index) => index < visible.length
            ? _row(context, visible[index])
            : _loadMoreFooter(),
      ),
    );
  }

  /// Load-more footer (slice 4): one 48dp target whose semantics
  /// label carries both the action and the honest showing count,
  /// e.g. 'Load more, Showing 50 of 120'.
  Widget _loadMoreFooter() {
    final showing =
        s.showingCount(_pagination.visibleCount, _pagination.totalCount);
    return Padding(
      padding: const EdgeInsets.all(12),
      child: Semantics(
        button: true,
        label: '${s.loadMore}, $showing',
        onTap: _loadMore,
        excludeSemantics: true,
        child: OutlinedButton(
          onPressed: _loadMore,
          style: OutlinedButton.styleFrom(
            minimumSize:
                const Size.fromHeight(KnowledgeTokens.minTouchTarget),
          ),
          child: Text('${s.loadMore} — $showing'),
        ),
      ),
    );
  }

  Widget _stateMessage(
      IconData icon, String text, String action, VoidCallback onAction) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(icon, size: 48, color: KnowledgeTokens.navy),
            const SizedBox(height: 12),
            // O3-03: empty/error state title is a heading.
            Semantics(
              header: true,
              child: Text(text, textAlign: TextAlign.center),
            ),
            const SizedBox(height: 12),
            FilledButton(onPressed: onAction, child: Text(action)),
          ],
        ),
      ),
    );
  }

  IconData _iconFor(KnowledgeKind kind) {
    switch (kind) {
      case KnowledgeKind.document:
        return Icons.description;
      case KnowledgeKind.image:
        return Icons.image;
      case KnowledgeKind.archive:
        return Icons.archive;
      case KnowledgeKind.link:
        return Icons.link;
      case KnowledgeKind.note:
        return Icons.note;
    }
  }

  String _badge(KnowledgeItem item) {
    if (item.uploadState == LocalUploadState.uploading) {
      return s.uploading((item.uploadProgress * 100).round());
    }
    if (item.uploadState == LocalUploadState.failed) return s.uploadFailed;
    if (item.isReplaced) return s.replaced;
    if (item.isNew(_now)) return s.isNew;
    return '';
  }

  /// File-name title: middle-truncated (extension preserved), match
  /// highlighted, bidi-isolated inside the Arabic row (review R4).
  Widget _title(KnowledgeItem item) {
    final display = middleTruncate(item.name, 42);
    final span = matchSpan(display, _query);
    const base = TextStyle(fontSize: 15);
    if (span == null) {
      return Text(bidiIsolate(display),
          style: base, maxLines: 2, overflow: TextOverflow.ellipsis);
    }
    return Text.rich(
      TextSpan(children: [
        const TextSpan(text: '\u2066'),
        TextSpan(text: display.substring(0, span.start)),
        TextSpan(
          text: display.substring(span.start, span.end),
          style: const TextStyle(
            fontWeight: FontWeight.bold,
            backgroundColor: Color(0xFFFFE9A8),
          ),
        ),
        TextSpan(text: display.substring(span.end)),
        const TextSpan(text: '\u2069'),
      ]),
      style: base,
      maxLines: 2,
      overflow: TextOverflow.ellipsis,
    );
  }

  Widget _row(BuildContext context, KnowledgeItem item) {
    final badge = _badge(item);
    final relative = formatRelativeTime(s, item.changedAt, _now);
    // ONE merged screen-reader label (review R4): name, type, size,
    // owner, relative time and replaced/new/upload state. Children are
    // excluded so nothing is read twice; the tap action lives here.
    final parts = <String>[
      item.name,
      if (item.extension.isNotEmpty) item.extension,
      s.formatSize(item.sizeBytes),
      item.owner,
      relative,
      if (item.isReplaced) s.replaced,
      if (!item.isReplaced && item.isNew(_now)) s.isNew,
      if (item.uploadState == LocalUploadState.uploading ||
          item.uploadState == LocalUploadState.failed)
        badge,
    ];
    Future<void> open() async {
      // Slice 5: capture the reader's place before leaving — query,
      // filter, sort, revealed pagination window and scroll offset —
      // and restore it verbatim on return. No reload happens on the
      // way back: the snapshot already in memory is still the one
      // the reader was looking at.
      final saved = KnowledgeListViewState(
        query: _query,
        filter: _filter,
        sort: _sort,
        visibleCount: _pagination.visibleCount,
        scrollOffset:
            _scrollController.hasClients ? _scrollController.offset : 0,
      );
      // Slice 3: the detail screen fetches by id through the adapter
      // itself (loading / not-found / error-retry / newer-version
      // states live there); the row item is only the seed. Slice 5:
      // it also receives the list snapshot + cache policy so a stale
      // cached copy is labelled there with the same 15-minute rule.
      await Navigator.of(context).push(
        MaterialPageRoute(
          builder: (_) => KnowledgeDetailScreen(
            item: item,
            strings: s,
            repository: widget.repository,
            adapter: widget.adapter,
            snapshot: _snapshot,
            cachePolicy: widget.cachePolicy,
            now: widget.now,
          ),
        ),
      );
      if (!mounted) return;
      setState(() {
        _query = saved.query;
        _filter = saved.filter;
        _sort = saved.sort;
        if (_searchController.text != saved.query) {
          _searchController.text = saved.query;
        }
        _pagination.restoreVisibleCount(saved.visibleCount);
      });
      // Restore the scroll position after the rebuilt list lays out;
      // jump (no animation) so the reader lands exactly where they
      // left, clamped to the current scroll extent.
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (!mounted || !_scrollController.hasClients) return;
        final position = _scrollController.position;
        final target = saved.scrollOffset
            .clamp(position.minScrollExtent, position.maxScrollExtent);
        if ((_scrollController.offset - target).abs() > 0.5) {
          _scrollController.jumpTo(target);
        }
      });
    }
    return Semantics(
      button: true,
      label: parts.join(', '),
      onTap: () => open(),
      excludeSemantics: true,
      child: ListTile(
        minTileHeight: KnowledgeTokens.minTouchTarget,
        leading: Icon(_iconFor(item.kind), color: KnowledgeTokens.navy),
        title: _title(item),
        subtitle: Text(
            '${item.owner} • ${bidiIsolate(s.formatSize(item.sizeBytes))} • $relative'),
        trailing: badge.isEmpty
            ? null
            : Chip(
                label: Text(badge),
                visualDensity: VisualDensity.compact,
              ),
        onTap: () => open(),
      ),
    );
  }
}
