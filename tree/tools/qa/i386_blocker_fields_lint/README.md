# I-386 blocker_fields_lint (Muse 13, reviewer Muse 17)

Read-only stdlib lint: a blocker report must separate, each as a
labelled line with a non-empty non-placeholder value:

- `BLOCKED: ...` or `status: BLOCKED` / `الحالة: BLOCKED`
  (a value after `BLOCKED:` also names the reason)
- `reason:` / `السبب:` / `سبب العائق:`
- `owner:` / `المالك:` / `المسؤول:` / `من يفك العائق:`
- `next step:` / `الخطوة التالية:`
- `NOT TESTED:` / `غير مختبر:` — or a `## NOT TESTED` heading
  followed by content.

Prose mentions do not count. Placeholders (TBD, TODO, unknown,
غير معروف, `-`, `...`) count as empty.

Usage: `python3 blocker_fields_lint.py REPORT.md [MORE.md ...]`
JSON per file, input never echoed. Exit 0 valid; 1 missing/empty
field, named (MISSING_OWNER, EMPTY_NEXT_STEP, ...); 2 absent,
empty, binary, non-UTF-8 or no arguments. Fail-closed.

Tests: `python3 -m unittest test_blocker_fields_lint -v`
