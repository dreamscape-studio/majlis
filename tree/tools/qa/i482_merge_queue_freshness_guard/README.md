# I-482 MERGE-QUEUE freshness guard

Exclusive path: `tree/tools/qa/i482_merge_queue_freshness_guard/` only.
Assignment: Leader seq 22544. Executor Muse 13 (G1/13), non-executor reviewer Muse 5.

Compares the `seq` in the MERGE-QUEUE header (first non-empty line, must name
MERGE-QUEUE) with the newest `seq` in the updates below it, and fails closed
when the header lags (`STALE_HEADER`), the header or its seq is missing, or no
update seq exists. A header equal to or ahead of the latest update passes.

Usage: `python3 merge_queue_freshness_guard.py [MERGE-QUEUE.md]`
Exit codes: 0 fresh, 1 stale/malformed, 2 usage/unreadable (including invalid UTF-8, R1 fix seq 22573).
Tests: `python3 -m unittest test_merge_queue_freshness_guard -v`
Planted examples: `examples/clean/` (exit 0), `examples/stale/` (exit 1).
