/// Plain-main tests: `dart test/recent_search_guard_test.dart`
import '../recent_search_guard.dart';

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

bool eq(List<String> a, List<String> b) =>
    a.length == b.length &&
    List.generate(a.length, (i) => a[i] == b[i]).every((e) => e);

void main() {
  const guard = RecentSearchGuard(maxItems: 3);

  check('newest-first', eq(guard.add(['b', 'a'], 'c'), ['c', 'b', 'a']));
  check('cap', eq(guard.add(['c', 'b', 'a'], 'd'), ['d', 'c', 'b']));
  check('dedupe-case-insensitive',
      eq(guard.add(['Majlis', 'gate'], 'MAJLIS'), ['MAJLIS', 'gate']));
  check('dedupe-arabic-exact',
      eq(guard.add(['مجلس', 'معرفة'], 'مجلس'), ['مجلس', 'معرفة']));
  check('ignore-empty', eq(guard.add(['a'], '   '), ['a']));
  check('ignore-null', eq(guard.add(['a'], null), ['a']));
  check('ignore-control-only', eq(guard.add(['a'], '\u0000\u202E'), ['a']));
  check('strip-controls', eq(guard.add([], 'مج\u0000لس'), ['مجلس']));
  check('collapse-whitespace', eq(guard.add([], '  merge   gate '), ['merge gate']));
  check('dirty-list-normalized',
      eq(guard.normalizeList([' A ', 'a', '', 'b', 'B', 'c', 'd']),
          ['A', 'b', 'c']));
  final original = ['a', 'b'];
  guard.add(original, 'c');
  check('input-not-mutated', eq(original, ['a', 'b']));
  check('empty-list-empty-query', guard.add([], '').isEmpty);
  check('default-cap-10',
      const RecentSearchGuard()
              .add(List.generate(20, (i) => 'q$i'), 'new')
              .length ==
          10);

  print('RESULT passed=$_passed failed=$_failed');
  if (_failed > 0) throw StateError('$_failed test(s) failed');
}
