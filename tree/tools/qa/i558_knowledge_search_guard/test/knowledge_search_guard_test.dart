/// Plain-main tests (no package:test dependency): `dart test/knowledge_search_guard_test.dart`
/// Exits non-zero on the first failure count > 0.
import '../knowledge_search_guard.dart';

int _passed = 0;
int _failed = 0;

void check(String name, bool condition) {
  if (condition) {
    _passed++;
    print('PASS $name');
  } else {
    _failed++;
    print('FAIL $name');
  }
}

void main() {
  const guard = KnowledgeSearchGuard();

  // Empty family: safe empty result, no search, no crash.
  for (final raw in <String?>[null, '', '   ', '\t\n ', '\u0000\u0007']) {
    final r = guard.guard(raw);
    check('empty:${raw.runtimeType}:${raw?.length}',
        r.status == KnowledgeSearchStatus.empty &&
            r.sanitizedQuery.isEmpty &&
            !r.canSearch &&
            r.messageAr.isNotEmpty);
  }

  // Normal Arabic and Latin queries pass, trimmed and collapsed.
  final ar = guard.guard('  مجلس   المعرفة ');
  check('ok-arabic',
      ar.status == KnowledgeSearchStatus.ok && ar.sanitizedQuery == 'مجلس المعرفة' && ar.canSearch);
  final en = guard.guard('merge\tgate');
  check('ok-latin-collapse',
      en.status == KnowledgeSearchStatus.ok && en.sanitizedQuery == 'merge gate');

  // Control characters are stripped, never reach search.
  final ctl = guard.guard('مج\u0000لس\u202Eة');
  check('control-stripped',
      ctl.status == KnowledgeSearchStatus.controlCharacters &&
          ctl.sanitizedQuery == 'مجلسة' &&
          ctl.canSearch);
  final bom = guard.guard('\uFEFFبحث');
  check('bom-stripped',
      bom.status == KnowledgeSearchStatus.controlCharacters &&
          bom.sanitizedQuery == 'بحث');

  // Over-long: truncated to the rune cap on a character boundary.
  final long = guard.guard('ب' * 500);
  check('too-long-arabic',
      long.status == KnowledgeSearchStatus.tooLong &&
          long.sanitizedQuery.runes.length ==
              KnowledgeSearchGuard.maxQueryRunes &&
          long.canSearch);
  final emoji = guard.guard('😀' * 200);
  check('too-long-emoji-runes',
      emoji.status == KnowledgeSearchStatus.tooLong &&
          emoji.sanitizedQuery.runes.length ==
              KnowledgeSearchGuard.maxQueryRunes);
  final exact = guard.guard('a' * KnowledgeSearchGuard.maxQueryRunes);
  check('exact-cap-ok', exact.status == KnowledgeSearchStatus.ok);

  // Precedence: tooLong wins over controlCharacters (documented order).
  final both = guard.guard('${'x' * 200}\u0001');
  check('precedence-too-long', both.status == KnowledgeSearchStatus.tooLong);

  print('RESULT passed=$_passed failed=$_failed');
  if (_failed > 0) {
    throw StateError('$_failed test(s) failed');
  }
}
