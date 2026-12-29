# I-388 review_verdict_lint (Muse 13, reviewer Muse 17)

Read-only stdlib lint: a review report must carry labelled lines
(English or Arabic) with non-empty, non-placeholder values:

- `verdict:` / `الحكم:` — first word مقبولة/مرفوضة (or مقبول/مرفوض,
  accepted/rejected); anything else is MALFORMED_VERDICT.
- `evidence:` / `الدليل:`
- `NOT TESTED:` / `غير مختبر:` — or a `## NOT TESTED` heading
  followed by content.

Prose mentions do not count. Placeholders (TBD, TODO, none,
غير معروف, `-`, `...`) count as empty.

Usage: `python3 review_verdict_lint.py REPORT.md [MORE.md ...]`
JSON per file, input never echoed. Exit 0 valid; 1 missing/empty/
malformed field, named; 2 absent, empty, binary, non-UTF-8 or no
arguments. Fail-closed.

Tests: `python3 -m unittest test_review_verdict_lint -v`
