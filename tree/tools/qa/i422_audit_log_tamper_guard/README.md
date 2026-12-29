# I-422 audit_log_tamper_guard (tools/qa/i422_audit_log_tamper_guard/)

Read-only stdlib guard for audit-log tamper evidence. Input is
JSON Lines: each entry has integer `seq` (+1 per line), `prev`
(previous entry's `hash`, or `GENESIS` first), `event`, and `hash`
= sha256 of canonical JSON {seq, prev, event} (sorted keys, compact
separators, UTF-8).

An edited entry fails `AUDIT_HASH_MISMATCH`, a deleted entry fails
`AUDIT_ENTRY_MISSING` + `AUDIT_CHAIN_BROKEN`, a reordered or
duplicated entry fails `AUDIT_ORDER_BROKEN` (+ chain), a forged
first link fails `AUDIT_CHAIN_BROKEN`, malformed lines/fields fail
`AUDIT_ENTRY_MALFORMED`, and a literal secret/token/password/key (plain or JSON field)
fails `SECRET_LITERAL` (never echoed; placeholders fine).

Exit 0 clean, 1 violations, 2 missing/empty/non-UTF-8 input
(fail closed; 2 beats 1 in a batch). JSON output, codes only.

Run: `python3 audit_log_tamper_guard.py <file>...`
Tests: `python3 -m unittest`
