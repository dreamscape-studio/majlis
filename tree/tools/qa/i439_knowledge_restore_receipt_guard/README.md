# I-439 — Knowledge-restore receipt guard

Read-only stdlib guard for Majlis knowledge-file restore receipts, in
`tools/qa/i439_knowledge_restore_receipt_guard/` only. It validates the
receipt only; it never restores any file.

A receipt is accepted only with: an explicit `actor`
(`KNOWLEDGE_RESTORE_WITHOUT_ACTOR`), an explicit scope with no wildcard
anywhere, not even partial (`KNOWLEDGE_RESTORE_WITHOUT_SCOPE` /
`KNOWLEDGE_RESTORE_SCOPE_NOT_EXPLICIT`), a declared `status` — one of
`restored`, `completed`, `confirmed`, `verified`
(`KNOWLEDGE_RESTORE_WITHOUT_STATUS` /
`KNOWLEDGE_RESTORE_STATUS_NOT_DECLARED`) — a valid ISO-8601 `timestamp`
(or `restored_at`) carrying a timezone (`MISSING_TIMESTAMP` /
`INVALID_TIMESTAMP` / `TIMESTAMP_IN_FUTURE`), and matching SHA-256
`source_sha256` / `target_sha256` fingerprints (aliases
`source_fingerprint` / `target_fingerprint`):
`KNOWLEDGE_RESTORE_WITHOUT_SOURCE_FINGERPRINT`,
`KNOWLEDGE_RESTORE_WITHOUT_TARGET_FINGERPRINT`,
`KNOWLEDGE_RESTORE_SOURCE_FINGERPRINT_INVALID`,
`KNOWLEDGE_RESTORE_TARGET_FINGERPRINT_INVALID`,
`KNOWLEDGE_RESTORE_FINGERPRINT_MISMATCH` (case-insensitive compare).
Empty or absent receipts fail closed (`MISSING_RECEIPT`), duplicate ids are
`DUPLICATE_RECEIPT_ID`, and a literal secret in a named field at any depth
(key normalized, so `api-key` counts) or a Bearer/`sk-`/`ghp_`/`name=value`
pattern is `SECRET_LITERAL` and is never printed. Declared placeholders
(e.g. `redacted`) are exempt.

Usage: `python3 knowledge_restore_receipt_guard.py <file.json> [...]`
Output is JSON codes only; input text is never echoed.
Exit codes: 0 clean, 1 violations, 2 unreadable/invalid input
(missing, empty, non-UTF-8, invalid JSON, duplicate keys; dominates a batch).

Samples: `samples/clean.json` exits 0, `samples/planted.json` exits 1.
Tests: `python3 -m unittest test_knowledge_restore_receipt_guard -v`.
Verify the bundle with `sha256sum -c MANIFEST.sha256`.
