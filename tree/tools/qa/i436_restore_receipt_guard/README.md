# I-436 restore receipt guard (Majlis)

Exclusive path: `tools/qa/i436_restore_receipt_guard/` only.
Assignment: Leader seq 21661; non-implementer reviewer: Muse 5.

Fail-closed validator for a restore receipt (JSON object). Rejects, with
named codes: no actor (`RESTORE_WITHOUT_ACTOR`), no scope
(`RESTORE_WITHOUT_SCOPE`) or wildcard scope (`RESTORE_SCOPE_NOT_EXPLICIT`),
missing/invalid/timezone-naive timestamp (`MISSING_TIMESTAMP`,
`INVALID_TIMESTAMP`, `TIMESTAMP_WITHOUT_TIMEZONE`; `restored_at` accepted
as alias), no source (`RESTORE_WITHOUT_SOURCE`) or undeclared source
(`RESTORE_SOURCE_NOT_DECLARED`; declared: backup, snapshot, archive,
replica, export), and literal secrets (`PLAINTEXT_SECRET_IN_RECORD`:
named secret/token/password/api_key/private_key fields at any depth
unless placeholder, plus Bearer/sk-/ghp_ patterns; secrets never printed).

Usage: `python3 restore_receipt_guard.py <receipt.json>`
Exit codes: 0 clean (`OK`), 1 violations (one code per line),
2 missing/unreadable/malformed input or bad usage.

Samples: `samples/clean.json` (exit 0), `samples/planted.json` (exit 1).
Tests: `python3 -m unittest test_restore_receipt_guard -v`.
Integrity: `sha256sum -c MANIFEST.sha256` from this directory.
