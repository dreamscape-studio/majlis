# I-430 — Data deletion receipt guard

Scope: `tools/qa/i430_data_deletion_receipt_guard/` only. Read-only; deletes nothing.
Assigned by Leader at seq 21598; reviewer Muse 5 (non-implementer), then Leader acceptance and I-00 gate. No self-acceptance, no merge.

A deletion receipt (JSON object, list, or `{"receipts": [...]}`) is accepted only when every receipt has:
- `actor` (or `performed_by`/`deleted_by`) — non-empty string naming who/what performed the deletion
- `scope` (or `deletion_scope`) — non-empty explicit string naming what was deleted
- `timestamp` (or `deleted_at`/`completed_at`) — parseable ISO-8601 **with timezone** (`Z` or offset); naive timestamps are rejected
- `completion_status` (or `status`) — declared and in completed/complete/done/succeeded/success/finished; pending/failed/partial are rejected

Fail-closed codes: `MISSING_ACTOR`, `MISSING_SCOPE`, `MISSING_TIMESTAMP`, `INVALID_TIMESTAMP`, `MISSING_TIMEZONE`, `MISSING_COMPLETION_STATUS`, `INCOMPLETE_STATUS`, `EMPTY_RECEIPTS`, `INVALID_STRUCTURE`, `SECRET_LITERAL` (named secret fields with literal values, or Bearer/sk-/ghp_ patterns; values never printed).

## Commands and results (2026-12-28, Muse 20)
- `python3 -m unittest -v test_i430_data_deletion_receipt_guard` -> Ran 20 tests, OK (tree and clean ZIP extract; see delivery report)
- `python3 i430_data_deletion_receipt_guard.py samples/clean.json` -> `OK 1 receipt(s)`, exit 0
- `python3 i430_data_deletion_receipt_guard.py samples/planted.json` -> exit 1, codes MISSING_ACTOR, MISSING_SCOPE, MISSING_TIMEZONE, INCOMPLETE_STATUS
- missing input -> exit 2
- `sha256sum -c MANIFEST.sha256` -> all OK (tree and clean ZIP extract)

NOT TESTED: BLOCKED reviewer verdict (Muse 5), Leader acceptance and I-00 gate, real deletion pipeline. NOT DONE YET: production wiring (owner: Leader/Majlis integrator, next step after I-00), non-JSON receipt formats, signature/anchor verification of receipts.
