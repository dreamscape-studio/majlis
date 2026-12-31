import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/knowledge/knowledge.dart';

import 'knowledge_strings_fixtures.dart';

KnowledgeItem item(String name, {String owner = 'Muse 8', int size = 100,
    DateTime? added, DateTime? replaced, String? taskNumber,
    KnowledgeKind kind = KnowledgeKind.document}) {
  return KnowledgeItem(
    id: name, name: name, kind: kind, owner: owner, sizeBytes: size,
    addedAt: added ?? DateTime(2026, 12, 24), replacedAt: replaced,
    taskNumber: taskNumber,
  );
}

void main() {
  group('Arabic search normalisation', () {
    test('diacritics and alef forms match', () {
      expect(normalizeLight('الإدارة'), normalizeLight('الادارة'));
    });
    test('exact tier ranks before folded ة/ه tier', () {
      final exact = item('مدرسة.md');
      final folded = item('مدرسه.md');
      final result = applyQuery([folded, exact],
          query: 'مدرسة', filter: KnowledgeFilter.all,
          sort: KnowledgeSort.newest);
      expect(result.first.name, 'مدرسة.md');
      expect(matchTier(exact, 'مدرسة'), 0);
      expect(matchTier(folded, 'مدرسة'), 1);
    });
    test('finds by task number and by owner', () {
      final items = [item('I14-MUSE8-KNOWLEDGE-FILES-UX.md'), item('x.md', owner: 'Leader')];
      expect(applyQuery(items, query: 'I14', filter: KnowledgeFilter.all,
          sort: KnowledgeSort.newest).length, 1);
      expect(applyQuery(items, query: 'leader', filter: KnowledgeFilter.all,
          sort: KnowledgeSort.newest).length, 1);
    });
  });

  group('filters and sort', () {
    test('status filter and largest sort', () {
      final items = [
        item('MUSE8-STATUS.md', size: 10),
        item('I07-delivery.zip', size: 999),
      ];
      final status = applyQuery(items, query: '',
          filter: KnowledgeFilter.status, sort: KnowledgeSort.newest);
      expect(status.single.name, 'MUSE8-STATUS.md');
      final largest = applyQuery(items, query: '',
          filter: KnowledgeFilter.all, sort: KnowledgeSort.largest);
      expect(largest.first.sizeBytes, 999);
    });
    test('new badge is from addedAt, not replacedAt', () {
      final now = DateTime(2026, 12, 24, 22);
      final old = item('a.md', added: DateTime(2026, 12, 20),
          replaced: DateTime(2026, 12, 24, 21));
      expect(old.isNew(now), isFalse);
      expect(old.isReplaced, isTrue);
    });
    test('1000-item fixture search completes and returns matches', () {
      final items = [
        for (var i = 0; i < 1000; i++)
          item('ملف-$i-I07.md', owner: 'وكيل $i'),
      ];
      final sw = Stopwatch()..start();
      final result = applyQuery(items, query: 'I07',
          filter: KnowledgeFilter.all, sort: KnowledgeSort.newest);
      sw.stop();
      expect(result.length, 1000);
      // Budget from spec R3 is 300ms on device; recorded, not asserted
      // as a device claim here.
      // ignore: avoid_print
      print('search1000_ms=${sw.elapsedMilliseconds}');
    });
  });

  test('task-number search: I-14 and M-785 hyphen forms (R1)', () {
    final items = [
      item('I14-MUSE8-KNOWLEDGE-FILES-UX.md'),
      item('delivery-notes.md', taskNumber: 'M-785'),
      item('MUSE8-STATUS.md'),
    ];
    List<KnowledgeItem> q(String query) => applyQuery(items, query: query,
        filter: KnowledgeFilter.all, sort: KnowledgeSort.newest);
    expect(q('I-14').single.name, 'I14-MUSE8-KNOWLEDGE-FILES-UX.md');
    expect(q('i14').single.name, 'I14-MUSE8-KNOWLEDGE-FILES-UX.md');
    expect(q('M-785').single.name, 'delivery-notes.md');
    expect(q('M785').single.name, 'delivery-notes.md');
    expect(items.first.effectiveTaskNumber, 'I-14');
    expect(items.last.effectiveTaskNumber, isNull);
  });

  test('highlight span, middle truncation, bidi isolate (R4)', () {
    final span = matchSpan('I14-MUSE8-KNOWLEDGE-FILES-UX.md', 'I-14');
    expect(span, isNotNull);
    expect('I14-MUSE8-KNOWLEDGE-FILES-UX.md'.substring(span!.start, span.end),
        'I14');
    final truncated =
        middleTruncate('I14-MUSE8-KNOWLEDGE-FILES-UX.md', 20);
    expect(truncated.length, 20);
    expect(truncated.endsWith('.md'), isTrue);
    expect(truncated.contains('…'), isTrue);
    expect(bidiIsolate('a.md'), '\u2066a.md\u2069');
  });

  test('relative time Arabic and English (R4)', () {
    final now = DateTime(2026, 12, 24, 22);
    const ar = ArabicKnowledgeStrings();
    const en = EnglishKnowledgeStrings();
    expect(formatRelativeTime(ar, DateTime(2026, 12, 24, 20), now),
        'قبل ساعتين');
    expect(formatRelativeTime(ar, DateTime(2026, 12, 24, 21), now),
        'قبل ساعة');
    expect(formatRelativeTime(en, DateTime(2026, 12, 24, 20), now),
        '2 hours ago');
  });

  test('string keys unique, R2 labels present (counted automatically)', () {
    expect(knowledgeStringKeys.toSet().length, knowledgeStringKeys.length);
    expect(knowledgeStringKeys, containsAll(<String>[
      'knowledge.cancel', 'knowledge.view', 'knowledge.refresh',
      'knowledge.cachedError',
    ]));
    const ar = ArabicKnowledgeStrings();
    expect(ar.cancel, 'إلغاء');
    expect(ar.view, 'عرض');
    expect(ar.refresh, 'تحديث');
  });
}
