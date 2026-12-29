import 'knowledge_models.dart';

final _diacritics = RegExp(r'[ً-ٰٟـ]');

/// Light normalisation: strip Arabic diacritics/tatweel, unify alef forms.
String normalizeLight(String input) => input
    .replaceAll(_diacritics, '')
    .replaceAll(RegExp(r'[إأآ]'), 'ا')
    .toLowerCase()
    .trim();

/// Folded normalisation: additionally ة/ه and ى/ي (spec section 2).
String normalizeFolded(String input) =>
    normalizeLight(input).replaceAll('ة', 'ه').replaceAll('ى', 'ي');

/// Task-number normalisation: 'I-14', 'I14' and 'i-14' are the same
/// reference; likewise 'M-785' and 'M785' (spec section 2, review R1).
String normalizeTaskRef(String input) => normalizeLight(input)
    .replaceAllMapped(RegExp(r'([a-z])-(\d)'), (m) => '${m.group(1)}${m.group(2)}');

/// 0 = exact-tier match, 1 = folded-tier match, -1 = no match.
/// Exact matches always rank before folded matches. Fields: name, owner,
/// id and the explicit/derived task number, hyphen-insensitively, so
/// 'I-14' finds 'I14-MUSE8-KNOWLEDGE-FILES-UX.md'.
int matchTier(KnowledgeItem item, String query) {
  final q = query.trim();
  if (q.isEmpty) return 0;
  final fields = [
    item.name,
    item.owner,
    item.id,
    if (item.effectiveTaskNumber != null) item.effectiveTaskNumber!,
  ];
  final lightQ = normalizeLight(q);
  final taskQ = normalizeTaskRef(q);
  if (fields.any((f) =>
      normalizeLight(f).contains(lightQ) ||
      normalizeTaskRef(f).contains(taskQ))) {
    return 0;
  }
  final foldedQ = normalizeFolded(q);
  if (fields.any((f) => normalizeFolded(f).contains(foldedQ))) return 1;
  return -1;
}

/// Span of the query match inside [text], for match highlighting.
/// Index-mapped normalisation keeps offsets valid when diacritics are
/// stripped or a task-number hyphen is ignored. Null when no match.
class MatchSpan {
  const MatchSpan(this.start, this.end);
  final int start;
  final int end;
}

MatchSpan? matchSpan(String text, String query) {
  final q = query.trim();
  if (q.isEmpty) return null;
  for (final fold in [false, true]) {
    final norm = StringBuffer();
    final indexMap = <int>[];
    for (var i = 0; i < text.length; i++) {
      final ch = text[i];
      // Skip a task-number hyphen: letter '-' digit.
      if (ch == '-' &&
          norm.isNotEmpty &&
          RegExp(r'[a-z]').hasMatch(norm.toString()[norm.length - 1]) &&
          i + 1 < text.length &&
          RegExp(r'\d').hasMatch(text[i + 1])) {
        continue;
      }
      // Keep spaces: normalizeLight trims, which would drop them here.
      final n = ch == ' ' ? ' ' : (fold ? normalizeFolded(ch) : normalizeLight(ch));
      for (var j = 0; j < n.length; j++) {
        norm.write(n[j]);
        indexMap.add(i);
      }
    }
    final needle = fold ? normalizeFolded(q) : normalizeTaskRef(q);
    final at = norm.toString().indexOf(needle);
    if (at >= 0 && needle.isNotEmpty) {
      return MatchSpan(indexMap[at], indexMap[at + needle.length - 1] + 1);
    }
  }
  return null;
}

/// Middle truncation that preserves the extension:
/// 'I14-VERY-LONG-NAME.md' -> 'I14-VERY…NAME.md' (spec section 3).
String middleTruncate(String name, int maxChars) {
  if (name.length <= maxChars) return name;
  final dot = name.lastIndexOf('.');
  final ext = (dot > 0 && name.length - dot <= 10) ? name.substring(dot) : '';
  final stem = ext.isEmpty ? name : name.substring(0, dot);
  final budget = maxChars - 1 - ext.length; // 1 for the ellipsis
  if (budget < 4) return '${name.substring(0, maxChars - 1)}…';
  final head = (budget * 0.6).ceil();
  final tail = budget - head;
  return '${stem.substring(0, head)}…${stem.substring(stem.length - tail)}$ext';
}

/// Bidi isolation (LRI/PDI) so a Latin file name inside an Arabic row
/// keeps its own direction and cannot reorder neighbouring text.
String bidiIsolate(String text) => '\u2066$text\u2069';

bool passesFilter(KnowledgeItem item, KnowledgeFilter filter) {
  switch (filter) {
    case KnowledgeFilter.all:
      return true;
    case KnowledgeFilter.mine:
      return item.isMine;
    case KnowledgeFilter.status:
      return item.isStatusFile;
    case KnowledgeFilter.deliveries:
      return item.isDelivery;
    case KnowledgeFilter.images:
      return item.kind == KnowledgeKind.image;
    case KnowledgeFilter.linksNotes:
      return item.kind == KnowledgeKind.link ||
          item.kind == KnowledgeKind.note;
  }
}

/// Search + filter + sort. Changing sort never resets search/filter;
/// the caller keeps all three in state (spec section 2).
List<KnowledgeItem> applyQuery(
  List<KnowledgeItem> items, {
  required String query,
  required KnowledgeFilter filter,
  required KnowledgeSort sort,
}) {
  final scored = <(int, KnowledgeItem)>[];
  for (final item in items) {
    if (!passesFilter(item, filter)) continue;
    final tier = matchTier(item, query);
    if (tier < 0) continue;
    scored.add((tier, item));
  }
  int bySort(KnowledgeItem a, KnowledgeItem b) {
    switch (sort) {
      case KnowledgeSort.newest:
        return b.changedAt.compareTo(a.changedAt);
      case KnowledgeSort.oldest:
        return a.changedAt.compareTo(b.changedAt);
      case KnowledgeSort.largest:
        return b.sizeBytes.compareTo(a.sizeBytes);
      case KnowledgeSort.name:
        return normalizeLight(a.name).compareTo(normalizeLight(b.name));
    }
  }

  scored.sort((a, b) {
    final tier = a.$1.compareTo(b.$1);
    return tier != 0 ? tier : bySort(a.$2, b.$2);
  });
  return [for (final s in scored) s.$2];
}

/// Human size, LTR-isolated by the caller inside Arabic sentences.
String formatBytes(int bytes) {
  if (bytes < 1024) return '$bytes B';
  if (bytes < 1024 * 1024) return '${(bytes / 1024).toStringAsFixed(1)} KB';
  return '${(bytes / (1024 * 1024)).toStringAsFixed(1)} MB';
}
