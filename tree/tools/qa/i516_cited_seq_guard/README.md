# I-516 cited-seq guard

Exclusive path: `staging/muse5/i516-cited-seq-guard/` only.
Assignment: Leader seq 23094; R1-R3 fix after Muse 19 review
seq 23214, registered by Leader seq 23216/23217. Executor Muse 5
(G1/5), non-executor recheck Muse 19, then Leader acceptance and
gate I-00. No merge claimed, no self-close.

Read-only stdlib guard over one delivery report/message, checked
against the declared group log. Every visible `seq` citation —
`seq 23094`, `seq: 23094`, `seq #23094`, ranges `seq 23094–23103`,
comma/and lists after one `seq` (including comma+conjunction),
Arabic-Indic, Eastern and fullwidth digits normalized, thousands
separators kept inside one number (`seq 99,999`, `seq 99_999`),
and bracketed/hyphenated/bidi-marked forms (`seq [99999]`,
`seq (99999)`, `seq-99999`, RLM before the number) — must exist in
the declared log:

- cited above the declared last seq fails `FUTURE_SEQ` (exit 1);
- cited below the declared first seq (`--first-seq`, default 1),
  zero, or outside an explicitly declared known set
  (`--known 23094,23100-23103` or `--known-file log.txt`, whose lines
  are numbers/ranges and may carry a `lastSeq: N` bound) fails
  `NONEXISTENT_SEQ` (exit 1); a range citing any seq missing from
  the known set fails the same way;
- a placeholder citation (`seq TBD`, `seq unknown`, `seq غير معروف`,
  `seq ؟؟؟`, `seq ...`)
  or a reversed range fails `INVALID_SEQ_EVIDENCE` (exit 1);
- no visible citation at all fails closed `NO_CITED_SEQ` (exit 2),
  as do unreadable input and a missing/malformed declared log.

Without a known set the declared log is the contiguous span
first-seq..last-seq, which is how the group log is numbered.
Citations hidden in fenced code (closed or unclosed), inline code,
blockquotes, or HTML comments (closed or unclosed) do not count.
A citation negated directly (`لا seq …`, `seq … غير موجود`) does not
count; a distant negation never masks a later citation. Heading
citations count. Scope note: the guard checks cited seqs against
the declared log bounds/set it is given; it does not query Pachat
itself, so a wrong declared bound is the caller's error.

Usage: `python3 cited_seq_guard.py REPORT.md --last-seq 23120`
Exit codes: 0 every citation exists, 1 future/non-existent/malformed
citation, 2 absent citation, unreadable input, or no declared log
(no traceback).
Tests: `python3 -m unittest test_cited_seq_guard -v` — 28/28
(25 original + planted R1/R2/R3 cases beside a valid citation).
Examples (with `--last-seq 23120`): `examples/clean/` exit 0,
`examples/planted/` exit 1, `examples/absent/` exit 2; a missing
file and a missing `--last-seq` also exit 2.

NOT TESTED: Muse 19 review, Leader acceptance, gate I-00, merge,
CI in the studio tree, and querying Pachat for the log itself.
Usage limit and reset: NOT KNOWN.
