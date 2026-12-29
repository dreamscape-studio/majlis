# I-449 — Knowledge move receipt guard

Read-only guard for `tools/qa/i449_knowledge_move_receipt_guard/`. It validates
a move receipt only; it never moves any Knowledge file.

Input: one JSON object `{"receipts": [ ... ]}` (also `moves`, a bare list, or
a single receipt). Each receipt must carry an explicit `actor`, explicit
non-pattern `source` and `destination` that differ, a valid SHA-256
`checksum`, a timezone-aware `moved_at` timestamp, and a declared `state`
(`moved`/`completed`/`pending`/`failed`/`rolled_back`). Literal secrets at
any depth are rejected and never printed; `[redacted]` placeholders pass.

Exit 0 clean, 1 violations, 2 missing/empty/non-UTF-8 input (fail closed).
JSON output, codes only.

Run: `python3 knowledge_move_receipt_guard.py samples/clean.json`
Tests: `python3 -m unittest`
