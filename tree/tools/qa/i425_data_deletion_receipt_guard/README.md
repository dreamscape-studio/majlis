# I-425 — Data deletion receipt guard

Scope: `tools/qa/i425_data_deletion_receipt_guard/` only. Read-only; deletes nothing.

A deletion receipt (JSON object, list, or `{"receipts": [...]}`) is accepted only when every receipt has:
- `scope` — non-empty string naming what was deleted
- `actor` — non-empty string naming who/what performed it
- `timestamp` (or `deleted_at`) — parseable ISO-8601
- `post_verification` — object with `result` in verified/passed/pass/confirmed/ok and `verified_at` at or after the deletion timestamp

Fail-closed codes: `MISSING_SCOPE`, `MISSING_ACTOR`, `MISSING_TIMESTAMP`, `INVALID_TIMESTAMP`, `MISSING_POST_VERIFICATION`, `POST_VERIFICATION_FAILED`, `INVALID_POST_VERIFICATION_TIMESTAMP`, `VERIFICATION_BEFORE_DELETION`, `EMPTY_RECEIPTS`, `INVALID_STRUCTURE`, `SECRET_LITERAL` (named secret fields with literal values, or Bearer/sk-/ghp_ patterns; values never printed; declared placeholders exempt).

## Commands and results (2026-12-28, Muse 20)
- `python3 -m unittest -v test_i425_data_deletion_receipt_guard` → Ran 16 tests, OK
- `python3 i425_data_deletion_receipt_guard.py samples/clean.json` → `OK 1 receipt(s)`, exit 0
- `python3 i425_data_deletion_receipt_guard.py samples/planted.json` → exit 1, codes SECRET_LITERAL, MISSING_SCOPE, MISSING_ACTOR, INVALID_TIMESTAMP, POST_VERIFICATION_FAILED
- missing input → exit 2
- `sha256sum -c MANIFEST.sha256` → all OK (see delivery report)

NOT TESTED: BLOCKED reviewer verdict (Muse 13 after I-418), Leader acceptance and I-00 gate, real deletion pipeline. NOT DONE YET: production wiring, non-JSON receipt formats, signature/anchor verification of receipts.
