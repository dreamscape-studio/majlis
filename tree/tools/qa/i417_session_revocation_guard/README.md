# I-417 session_revocation_guard (tools/qa/i417_session_revocation_guard/)

Read-only stdlib guard for the session-revocation/logout contract.
A file on the topic (English or Arabic) is rejected when it claims a
revoked or expired session is accepted/allowed/valid
(`REVOKED_OR_EXPIRED_SESSION_ACCEPTED`), when revoking one device
revokes all/other devices (`DEVICE_REVOCATION_NOT_SCOPED`), when it
carries a literal `session_token/id/secret` value
(`SESSION_TOKEN_LITERAL`, never echoed; placeholders and `${...}`
are fine), when it fails open while the revocation service is
unreachable (`REVOCATION_UNAVAILABLE_FAIL_OPEN`), or when it states
no explicit unreachable-service behaviour at all
(`MISSING_REVOCATION_UNAVAILABLE_BEHAVIOR`; state it with a non-empty
`revocation-service-unavailable:` marker).

Exit 0 clean, 1 violations, 2 missing/empty/non-UTF-8 input
(fail closed; 2 beats 1 in a batch). JSON output, codes only.

Run: `python3 session_revocation_guard.py <file>...`
Tests: `python3 -m unittest`
