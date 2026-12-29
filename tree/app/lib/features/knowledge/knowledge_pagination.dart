// I-07 slice 4: pagination / virtualization guard for large knowledge
// lists. Owner: DreamScape Muse 8 (G1/8), assignment Leader seq 8652.
// Pure Dart (no Flutter import) so the guard is unit-testable without
// a widget tree: the list screen feeds it the filtered total, renders
// only [visibleSlice] through ListView.builder, and offers a
// load-more footer while [hasMore] is true. This bounds how many rows
// exist in the tree at once however large the snapshot is; it does
// not fetch anything — the adapter/legacy snapshot is already local.

/// Page-size guard over an already-loaded, already-filtered list.
///
/// Invariants:
/// - [visibleCount] starts at one page ([pageSize], default 50) and
///   never exceeds [totalCount].
/// - [loadMore] grows the window by one page, capped at the total;
///   at the end it is a no-op and returns false.
/// - [reset] returns to the first page; the screen calls it whenever
///   the query, filter, sort, or snapshot changes, so a new result
///   set never inherits a deep window from the previous one.
/// - [updateTotal] clamps the window when the total shrinks (for
///   example items removed under an expanded list), without dropping
///   below one page, so a regrowing total shows a full first page.
class KnowledgePaginationGuard {
  KnowledgePaginationGuard({
    this.pageSize = defaultPageSize,
    int total = 0,
  })  : assert(pageSize > 0, 'pageSize must be positive'),
        _total = total < 0 ? 0 : total,
        _limit = pageSize;

  /// Rows revealed per page when the caller does not override it.
  static const int defaultPageSize = 50;

  final int pageSize;

  int _total;
  int _limit;

  /// Total rows in the current filtered result set.
  int get totalCount => _total;

  /// Rows currently revealed: one page at first, capped at the total
  /// (so a 30-row result with page size 50 shows 30, and an empty
  /// result shows 0).
  int get visibleCount => _limit < _total ? _limit : _total;

  /// True while unrevealed rows remain behind the load-more footer.
  bool get hasMore => visibleCount < _total;

  /// Rows still hidden behind the footer (0 when fully revealed).
  int get remainingCount => _total - visibleCount;

  /// Sync the guard with the latest filtered total. Idempotent, so
  /// the screen may call it on every build; a shrunken total clamps
  /// the window (never below one page), a grown total keeps the
  /// window the reader already opened.
  void updateTotal(int total) {
    _total = total < 0 ? 0 : total;
    if (_total == 0) {
      _limit = pageSize;
    } else if (_limit > _total && _limit > pageSize) {
      // Clamp to the shrunken total, but keep at least one page so a
      // later regrowth does not strand the reader on a partial page.
      _limit = _total > pageSize ? _total : pageSize;
    }
  }

  /// Reveal the next page. Returns true when the window grew, false
  /// when everything was already visible.
  bool loadMore() {
    if (!hasMore) return false;
    final next = _limit + pageSize;
    _limit = next < _total ? next : _total;
    return true;
  }

  /// Slice 5: restore a previously revealed window (returning from
  /// the detail screen). [count] is clamped to at least one page
  /// and at most the current total; a non-positive count is a no-op
  /// beyond the one-page floor. Restoring never fetches and never
  /// resets the reader to the first page.
  void restoreVisibleCount(int count) {
    if (count <= pageSize) {
      _limit = pageSize;
      return;
    }
    _limit = _total > 0 && count > _total ? _total : count;
  }

  /// Back to the first page, optionally syncing a new total in the
  /// same step (query/filter/sort/snapshot change in the screen).
  void reset({int? total}) {
    _limit = pageSize;
    if (total != null) updateTotal(total);
  }

  /// The revealed prefix of [items]. Pure: it reads the window but
  /// does not sync the total, so call [updateTotal] (or [reset] with
  /// a total) first when the result set changed. The clamp here also
  /// keeps the slice safe if [items] is shorter than the last total.
  List<T> visibleSlice<T>(List<T> items) {
    final end = visibleCount < items.length ? visibleCount : items.length;
    return items.sublist(0, end);
  }
}
