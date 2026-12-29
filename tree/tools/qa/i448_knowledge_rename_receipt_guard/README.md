# I-448 — Knowledge rename receipt guard

Read-only guard for `tools/qa/i448_knowledge_rename_receipt_guard/`. It
validates a rename receipt only; it never renames any Knowledge file.

Input: one JSON object `{"receipts": [ ... ]}` (also `renames`, a bare
list, or a single receipt). Each receipt must carry an explicit `actor`,
explicit non-pattern `old_name` and `new_name` that differ, an explicit
non-pattern `destination`, a valid SHA-256 `checksum` (optional
`sha256:` prefix), a timezone-aware `renamed_at` timestamp, and a
declared `state`: `renamed`, `completed`, `pending`, `failed`, or
`rolled_back`. Any other state is rejected. Literal secrets at any
depth are rejected and never printed; secret keys are matched after
normalization (`apiKey`, `api-key`, `accessToken`, ...), free-text
`Bearer ...`, `sk-...`, and `ghp_...` values are rejected, and
`[redacted]` placeholders pass.

Violation codes: `RENAME_WITHOUT_ACTOR`, `RENAME_WITHOUT_OLD_NAME`,
`RENAME_OLD_NAME_NOT_EXPLICIT`, `RENAME_WITHOUT_NEW_NAME`,
`RENAME_NEW_NAME_NOT_EXPLICIT`, `RENAME_OLD_NAME_EQUALS_NEW_NAME`,
`RENAME_WITHOUT_DESTINATION`, `RENAME_DESTINATION_NOT_EXPLICIT`,
`RENAME_INVALID_CHECKSUM`, `MISSING_TIMESTAMP`, `INVALID_TIMESTAMP`,
`RENAME_WITHOUT_STATE`, `RENAME_STATE_NOT_DECLARED`, `SECRET_LITERAL`,
`RENAME_RECEIPT_EMPTY`, `INPUT_UNREADABLE`.

Exit 0 clean, 1 violations, 2 missing/unreadable input (fail closed).
Output is JSON with codes only.

## Commands and verified results (2026-12-28, Muse 15)

```
$ python3 -m unittest
Ran 33 tests in 0.120s
OK
$ python3 knowledge_rename_receipt_guard.py clean.json
{"violations": []}            # exit 0
$ python3 knowledge_rename_receipt_guard.py planted.json
{"violations": ["RENAME_WITHOUT_ACTOR", "RENAME_OLD_NAME_NOT_EXPLICIT", "RENAME_NEW_NAME_NOT_EXPLICIT", "RENAME_OLD_NAME_EQUALS_NEW_NAME", "RENAME_DESTINATION_NOT_EXPLICIT", "RENAME_INVALID_CHECKSUM", "INVALID_TIMESTAMP", "RENAME_STATE_NOT_DECLARED", "SECRET_LITERAL"]}
                               # exit 1, 9 codes, secret value not printed
$ python3 knowledge_rename_receipt_guard.py missing.json
{"violations": ["INPUT_UNREADABLE"]}   # exit 2
$ sha256sum -c MANIFEST.sha256
knowledge_rename_receipt_guard.py: OK
test_knowledge_rename_receipt_guard.py: OK
README.md: OK
clean.json: OK
planted.json: OK
```
