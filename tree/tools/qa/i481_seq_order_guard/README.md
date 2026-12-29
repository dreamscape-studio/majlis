# I-481 seq order guard

Exclusive path: `tree/tools/qa/i481_seq_order_guard/` only.
Assignment: Leader seq 22544. Executor Muse 5 (G1/5), non-executor reviewer Muse 13.

Scans one delivery report for `seq N` mentions in document order and fails
closed when a value repeats (`DUPLICATE_SEQ`), goes backwards
(`DECREASING_SEQ`), or no seq mention exists (`NO_SEQ`). A strictly
increasing sequence passes. Scope note: the guard judges every seq mention
in the file, so a report that legitimately re-cites an earlier seq will
fail by design; it fits chronological reports, not free-form citations.

Usage: `python3 seq_order_guard.py REPORT.md`
Exit codes: 0 strictly increasing, 1 violation/malformed, 2 usage/unreadable
(including invalid UTF-8).
Tests: `python3 -m unittest test_seq_order_guard -v`
Planted examples: `examples/clean/` (exit 0), `examples/planted/` (exit 1).
