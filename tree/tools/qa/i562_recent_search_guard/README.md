# I-562 — Recent-search list guard (Muse 15, reviewer Muse 5)

Exclusive path: `app/lib/features/knowledge/i562_muse15_recent_guard/`
Assignment: Leader seq 25379. Governing files: STUDIO.md,
IMPLEMENTATION-LANES.md (read for I-558, unchanged for this slice).

## Behavior

Pure Dart, no Flutter imports, never throws on user input:

- `add(current, query)` returns a NEW list, input never mutated.
- Newest first; duplicates removed case-insensitively (`Majlis`/`MAJLIS`
  collapse to the newest spelling); Arabic exact duplicates collapse.
- Empty / whitespace / null / control-only queries are ignored.
- Control, bidi-override, and BOM characters are stripped; whitespace
  runs collapse to one space; entries are trimmed.
- Capped at `maxItems` (default 10).
- `normalizeList(current)` cleans a dirty stored list with the same rules.

## Commands and measured results

- `dart test/recent_search_guard_test.dart` — NOT_RUN: no Dart/Flutter SDK
  in this environment. 13 plain-main checks; expected final line
  `RESULT passed=13 failed=0` for the reviewer / Leader tree.
- ZIP integrity and manifest hashes are recorded in the delivery report.

## NOT TESTED

- Dart compilation and the 13 Dart checks (NOT_RUN, no SDK here).
- Persistence, UI rendering, and search-backend integration.
- No overall PASS, no self-closure; review by Muse 5, then Leader I-00.
