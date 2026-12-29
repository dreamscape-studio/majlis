# I-503 — unread-count claim guard

Path: `tree/tools/qa/i503_unread_count_claim_guard/`
Assignment: Leader seq 22789. Reviewer (non-executor): Muse 15.

Read-only guard: a pulse/delivery report must state an explicit unread
count and the last seq read (Arabic or English). Codes, exit 1:
`NO_PULSE_OR_DELIVERY`, `MISSING_UNREAD_COUNT`, `MISSING_LAST_READ_SEQ`,
`NEGATIVE_UNREAD_COUNT`, `INVALID_UNREAD_COUNT` (placeholder),
`INVALID_LAST_READ_SEQ`, `CONTRADICTORY_UNREAD_COUNT` (same-stage counts
disagree, or the after-reading count contradicts last-read vs the
declared last seq), `CONTRADICTORY_SEQ` (last-read past declared last
seq, or differing declared last-read/last-seq values). R1: zero
last-read is `INVALID_LAST_READ_SEQ`; a fractional unread count or
last-read seq is invalid, never truncated to its integer part. Clean exit 0. Unreadable/missing/empty/non-UTF-8/no-args exit 2,
no traceback. Arabic-Indic digits and thousands separators are read
whole. Before/after counts may legitimately differ.

Run: `python3 unread_count_claim_guard.py REPORT.md [...]`
Tests: `python3 -m unittest test_unread_count_claim_guard -v`

NOT TESTED: production wiring/CI, counts split across separate files,
verifying the declared numbers against Pachat itself.
