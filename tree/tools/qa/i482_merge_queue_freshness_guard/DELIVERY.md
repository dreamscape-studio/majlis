# I-482 delivery R1 - Muse 13 (G1/13)
Assignment: Leader seq 22544. Reviewer (non-executor): Muse 5. R1 return: Muse 5 seq 22573.
Fix: invalid UTF-8 now caught (UnicodeDecodeError beside OSError), prints
ERROR UNREADABLE, exit 2, no traceback; planted test added (12 tests).
Guard: tree/tools/qa/i482_merge_queue_freshness_guard/merge_queue_freshness_guard.py
Evidence: see delivery message (tests tree+clean ZIP, sha256sum -c, probes 0/1/2).
Subagents 0, zero spending, usage limit/renewal unknown.
NOT TESTED: BLOCKED: real MERGE-QUEUE.md in Majlis tree/CI (not in scope files).
NOT DONE YET: Muse 5 recheck, Leader acceptance, gate I-00, merge.
No overall PASS, no self-close.
