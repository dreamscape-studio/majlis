// I-07 slice 4: stale cached-version handling. Owner: DreamScape
// Muse 8 (G1/8), assignment Leader seq 8652. Pure Dart: decides
// whether a cached snapshot is old enough that the list must say so
// (stale banner with the cached time and a Refresh action) instead
// of presenting it as current. The cached-error and offline banners
// are unchanged and take precedence in the screen, so the reader
// never sees two banners explaining the same stale copy.

import 'knowledge_models.dart';

/// When a cached snapshot counts as stale.
///
/// A snapshot is stale only when it came from cache
/// ([KnowledgeSnapshot.fromCache]) and its age is strictly greater
/// than [staleAfter] (default 15 minutes): exactly at the threshold
/// it is not stale yet, and a [KnowledgeSnapshot.fetchedAt] in the
/// future (clock skew between writer and reader) is never stale.
/// Fresh cache and non-cache snapshots are never stale, however old
/// their fetch time looks.
///
/// The clock is injectable ([clock], or a per-call `now`) so tests
/// pin the boundary deterministically; production uses DateTime.now.
class KnowledgeCachePolicy {
  const KnowledgeCachePolicy({
    this.staleAfter = defaultStaleAfter,
    this.clock,
  });

  /// Age after which a cached copy must be labelled stale.
  static const Duration defaultStaleAfter = Duration(minutes: 15);

  final Duration staleAfter;

  /// Injectable clock; null means [DateTime.now].
  final DateTime Function()? clock;

  DateTime _now(DateTime? now) => now ?? clock?.call() ?? DateTime.now();

  /// Age of the cached copy at [now]; negative under clock skew.
  Duration cacheAge(KnowledgeSnapshot snapshot, {DateTime? now}) =>
      _now(now).difference(snapshot.fetchedAt);

  /// True when [snapshot] is a cached copy older than [staleAfter].
  bool isStale(KnowledgeSnapshot snapshot, {DateTime? now}) {
    if (!snapshot.fromCache) return false;
    final age = cacheAge(snapshot, now: now);
    if (age.isNegative) return false; // clock skew: not stale
    return age > staleAfter;
  }
}
