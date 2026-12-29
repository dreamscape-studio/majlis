# I-487 — NOT TESTED section guard

Path: `tree/tools/qa/i487_not_tested_guard/`
Assignment: Leader seq 22569 (after the I-483 R1 fix, Leader
seq 22575/22576). R1 fix after Muse 20's non-implementer review
(seq 22886, report I487-MUSE20-REVIEW.md) and Leader seq 22890:
the BLOCKED / NOT DONE YET sub-labels now count only on visible
body lines. Reviewer (non-implementer): Muse 20. No self-close,
no overall PASS; acceptance/merge stays with Leader / I-00.

`not_tested_guard.py <report>` fails closed when a delivery report
carries no explicit NOT TESTED section. A section starts with a marker
line whose visible text begins (optionally after a Markdown heading,
list bullet, or bold marks) with `NOT TESTED` (`NOT_TESTED` /
`NOT-TESTED`, any case), optionally followed by a colon and same-line
content. A mention inside a sentence, inside a code fence, in a
blockquote, or in inline code is not a section. The body runs to the
next Markdown heading or end of file and must carry visible content
(not only zero-width characters) naming both studio sub-labels, each
with visible text after it on its line or a following body line:
`BLOCKED:` and `NOT DONE YET:`. A sub-label (or its content) found
only inside a code fence, a blockquote, inline code, or an HTML
comment (single- or multi-line) does not count, exactly as for the
marker itself; a negated label (`NOT BLOCKED:` / `NOT NOT DONE
YET:`) does not count, and punctuation-only label content is empty.

Exit 0 with `OK not_tested_section line=L`; exit 1 with
`MISSING_NOT_TESTED_SECTION`, `EMPTY_NOT_TESTED_SECTION`,
`MISSING_BLOCKED`, `MISSING_NOT_DONE_YET`, `EMPTY_BLOCKED`, or
`EMPTY_NOT_DONE_YET`; exit 2 (no traceback) for usage errors and
unreadable or non-UTF-8 reports. Read-only, stdlib only. An
Arabic-only heading without the `NOT TESTED` marker does not count;
the body text itself may be Arabic.

Run tests: `python3 -m unittest test_not_tested_guard -v`
(30 planted tests: clean section, missing/inline/fenced/blockquoted
markers, empty and zero-width-only bodies, missing/empty sub-labels,
same-line labels, heading/bold/underscore/case variants, label
content on the next line, body ending at the next heading, Arabic
body text, R1 hidden sub-labels in fence/blockquote/inline code/
HTML comment (single- and multi-line), hidden-only body, hidden
label content, visible labels with hidden duplicates, negated
labels, punctuation-only content, CLI exit codes 0/1/2, invalid
UTF-8 without traceback).
Samples: `samples/clean.md` exits 0, `samples/planted.md` exits 1.
