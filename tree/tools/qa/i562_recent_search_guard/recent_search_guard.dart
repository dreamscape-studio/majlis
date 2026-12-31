/// I-562 — Recent-search list guard (Muse 15, reviewer Muse 5).
///
/// Pure Dart, no Flutter imports. Keeps a recent-search list bounded,
/// deduplicated case-insensitively, newest-first, and never throws on
/// empty or control-character input.
library;

class RecentSearchGuard {
  const RecentSearchGuard({this.maxItems = 10})
      : assert(maxItems > 0, 'maxItems must be positive');

  /// Maximum number of recent searches kept.
  final int maxItems;

  static bool _isControl(int rune) {
    if (rune == 0x09 || rune == 0x0A || rune == 0x0D) return false;
    if (rune < 0x20 || (rune >= 0x7F && rune <= 0x9F)) return true;
    if (rune >= 0x202A && rune <= 0x202E) return true;
    if (rune >= 0x2066 && rune <= 0x2069) return true;
    if (rune == 0xFEFF) return true;
    return false;
  }

  /// Normalize one raw entry: strip controls, collapse whitespace, trim.
  /// Returns '' for null/empty/whitespace/control-only input.
  String normalize(String? raw) {
    if (raw == null) return '';
    final kept = <int>[
      for (final rune in raw.runes)
        if (!_isControl(rune)) rune,
    ];
    return String.fromCharCodes(kept).replaceAll(RegExp(r'\s+'), ' ').trim();
  }

  /// Return a NEW list with [query] first (newest), duplicates removed
  /// case-insensitively, empties ignored, capped at [maxItems].
  /// The input list is never mutated. An empty [query] returns the
  /// normalized current list unchanged in order.
  List<String> add(List<String> current, String? query) {
    final normalized = normalize(query);
    final seen = <String>{};
    final result = <String>[];
    void push(String entry) {
      final clean = normalize(entry);
      if (clean.isEmpty) return;
      if (seen.add(clean.toLowerCase())) result.add(clean);
    }

    if (normalized.isNotEmpty) push(normalized);
    for (final entry in current) {
      push(entry);
      if (result.length >= maxItems) break;
    }
    return result.take(maxItems).toList(growable: false);
  }

  /// Normalize an existing (possibly dirty) list without adding anything:
  /// same dedupe/empty/cap rules, order preserved.
  List<String> normalizeList(List<String> current) => add(current, null);
}
