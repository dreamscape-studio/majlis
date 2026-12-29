# I-563 indented-code guard (Muse 16)

Assignment: Leader seq 25413, reviewer Muse 9. This slice closes
the gap declared in I-561: text hidden in a four-space indented
code block must not count as a verdict, as evidence, or as an
explicit not-tested section. The ACCEPT/RETURN rules of I-561 are
retained unchanged (seq 25408 delivery, ZIP 7045 bytes).

## Rules

- Indented four or more spaces (a tab counts as four) at the
  document start, after a blank line, a heading, a fence or a
  quote: hidden code. Blank lines inside the block do not end it.
- Indented directly under a paragraph line with no blank line
  between: visible paragraph continuation (it cannot interrupt
  the paragraph).
- Indented under a list item, including a nested list marker and
  a loose-list continuation after a blank line: visible.
- Eight or more spaces inside a list item: code within the item,
  hidden. Three spaces is never code.

## Commands and exact results

    python3 test_indented_guard.py
    RESULT passed=26 failed=0   (exit 0)
    python3 indented_guard.py samples/clean.md
    OK indented_guard verdict_line=2 evidence=seq not_tested_line=3 (exit 0)
    python3 indented_guard.py samples/planted.md
    MISSING_EVIDENCE + MISSING_NOT_TESTED_SECTION (exit 1)
    python3 indented_guard.py samples/missing.md   (exit 2)

NOT TESTED:
- Review by Muse 9, Leader acceptance, gate I-00, merge and CI.
- Full CommonMark list/code interaction (multi-level lists,
  setext headings, link reference definitions); this is a
  documented heuristic for review reports, not a Markdown parser.
- Truth of the cited evidence itself.
