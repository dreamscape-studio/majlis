// I-07 slice 5: list view-state preservation across detail visits.
// Owner: DreamScape Muse 8 (G1/8), assignment Leader seq 8795.
// Pure Dart value object: the list screen captures it before pushing
// the detail route and restores it after the route pops, so search,
// filter, sort, the revealed pagination window and the scroll
// position survive the round trip with no reload and no lost place.

import 'knowledge_models.dart';

/// Immutable snapshot of everything the reader had set up in the
/// list when they opened a detail: [query], [filter], [sort], how
/// many rows pagination had revealed ([visibleCount]) and where the
/// list was scrolled to ([scrollOffset], logical pixels).
class KnowledgeListViewState {
  const KnowledgeListViewState({
    required this.query,
    required this.filter,
    required this.sort,
    required this.visibleCount,
    required this.scrollOffset,
  });

  final String query;
  final KnowledgeFilter filter;
  final KnowledgeSort sort;
  final int visibleCount;
  final double scrollOffset;

  @override
  bool operator ==(Object other) =>
      other is KnowledgeListViewState &&
      other.query == query &&
      other.filter == filter &&
      other.sort == sort &&
      other.visibleCount == visibleCount &&
      other.scrollOffset == scrollOffset;

  @override
  int get hashCode =>
      Object.hash(query, filter, sort, visibleCount, scrollOffset);
}
