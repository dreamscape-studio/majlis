/// I-558 — Knowledge search guard (Muse 15, reviewer Muse 8).
///
/// Pure Dart, no Flutter imports, so it can run in the app, in tests, and
/// in any isolate. It never throws on user input: an empty, over-long, or
/// control-character query returns a safe result the UI can render as an
/// empty/error state instead of crashing or searching with raw controls.
library;

/// What the guard decided about a raw search query.
enum KnowledgeSearchStatus {
  /// Nothing searchable (null, empty, whitespace, or controls only).
  empty,

  /// Longer than [KnowledgeSearchGuard.maxQueryRunes]; truncated safely.
  tooLong,

  /// Contained control / bidi-override characters; they were stripped.
  controlCharacters,

  /// Usable as-is after trimming.
  ok,
}

/// Immutable, render-ready outcome of [KnowledgeSearchGuard.guard].
class KnowledgeSearchResult {
  const KnowledgeSearchResult({
    required this.status,
    required this.sanitizedQuery,
    required this.messageAr,
    required this.messageEn,
  });

  final KnowledgeSearchStatus status;

  /// The only string a caller may pass to search. Empty when [status] is
  /// [KnowledgeSearchStatus.empty]; never contains control characters and
  /// never exceeds [KnowledgeSearchGuard.maxQueryRunes] runes.
  final String sanitizedQuery;

  /// Arabic user-facing explanation (empty string when [status] is ok).
  final String messageAr;

  /// English user-facing explanation (empty string when [status] is ok).
  final String messageEn;

  /// True when a search may run with [sanitizedQuery].
  bool get canSearch => status != KnowledgeSearchStatus.empty;
}

class KnowledgeSearchGuard {
  const KnowledgeSearchGuard();

  /// Hard cap on query length, in runes (not UTF-16 code units), so an
  /// Arabic/emoji query is truncated on a character boundary.
  static const int maxQueryRunes = 120;

  static bool _isControl(int rune) {
    if (rune == 0x09 || rune == 0x0A || rune == 0x0D) return false; // ws
    if (rune < 0x20 || (rune >= 0x7F && rune <= 0x9F)) return true;
    // Bidi overrides / isolates and BOM: classic spoofing vectors in a
    // search box, never legitimate query text.
    if (rune >= 0x202A && rune <= 0x202E) return true;
    if (rune >= 0x2066 && rune <= 0x2069) return true;
    if (rune == 0xFEFF) return true;
    return false;
  }

  /// Guard [raw] and return a safe result. Never throws.
  KnowledgeSearchResult guard(String? raw) {
    if (raw == null) return _empty();
    var sawControl = false;
    final kept = <int>[];
    for (final rune in raw.runes) {
      if (_isControl(rune)) {
        sawControl = true;
      } else {
        kept.add(rune);
      }
    }
    // Collapse whitespace runs (incl. tabs/newlines) to single spaces.
    final collapsed = String.fromCharCodes(kept)
        .replaceAll(RegExp(r'\s+'), ' ')
        .trim();
    if (collapsed.isEmpty) return _empty();

    final runes = collapsed.runes.toList();
    if (runes.length > maxQueryRunes) {
      return KnowledgeSearchResult(
        status: KnowledgeSearchStatus.tooLong,
        sanitizedQuery: String.fromCharCodes(runes.take(maxQueryRunes)),
        messageAr: 'بحث طويل جدًا؛ قُصّ إلى $maxQueryRunes حرفًا.',
        messageEn: 'Search too long; trimmed to $maxQueryRunes characters.',
      );
    }
    if (sawControl) {
      return KnowledgeSearchResult(
        status: KnowledgeSearchStatus.controlCharacters,
        sanitizedQuery: collapsed,
        messageAr: 'أُزيلت أحرف تحكم غير مسموحة من البحث.',
        messageEn: 'Removed disallowed control characters from the search.',
      );
    }
    return KnowledgeSearchResult(
      status: KnowledgeSearchStatus.ok,
      sanitizedQuery: collapsed,
      messageAr: '',
      messageEn: '',
    );
  }

  KnowledgeSearchResult _empty() => const KnowledgeSearchResult(
        status: KnowledgeSearchStatus.empty,
        sanitizedQuery: '',
        messageAr: 'اكتب كلمة للبحث في المعرفة.',
        messageEn: 'Type a word to search the knowledge base.',
      );
}
