# I-470 conversation-export redaction guard

Read-only stdlib guard for Majlis conversation-export receipts in
`majlis/qa/i470-conversation-export-redaction-guard/`; validates receipts
only, never exports anything. Input `{"max_messages": <positive int>,
"exports": [...]}`; each receipt: `id`, `conversation_id`, `requested_by`,
`format` (json/txt/html), `message_count`, `redacted_count`,
`secret_scan` (must be `pass`), `includes_attachments`, `attachment_count`,
`created_at`, `expires_at` (epoch s, retention <= 30d), `checksum_sha256`
(lowercase hex, non-constant).

Run: `python3 conversation_export_redaction_guard.py <file.json>`; exit 0
clean, 1 violations (codes only, secrets never echoed), 2 unreadable/
invalid (incl. duplicate JSON keys, NaN/Infinity). Fail-closed on empty
list, undeclared/non-positive/boolean cap, unknown/missing fields,
placeholder ids, duplicate id, bad format, boolean/negative counts,
message_count over cap (==cap ok), redacted over total, secret_scan not
pass, attachments excluded but counted, expiry not after creation,
retention over 30d (==30d ok), bad checksum, literal secret at any depth.

Tests: `python3 -m unittest test_conversation_export_redaction_guard -v`
