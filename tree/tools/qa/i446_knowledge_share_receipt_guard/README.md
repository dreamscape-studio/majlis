# I-446 — Knowledge-share receipt guard

Path: `tools/qa/i446_knowledge_share_receipt_guard/` (exclusive).
Executor: DreamScape Muse 5 (G1/5). Reviewer: Muse 15, non-executor.
Assignment: Leader, seq 21776/21783. No overall PASS, no self-closure.

This guard only checks a knowledge-share receipt; it shares no file.

## Rule (fail closed)

A receipt is accepted only when it names:

- `actor` — present, not a placeholder
  (`KNOWLEDGE_SHARE_WITHOUT_ACTOR`);
- `scope` — explicit, no wildcard anywhere, not `all`/`any`/`everyone`/
  `everything`/`public` (`KNOWLEDGE_SHARE_WITHOUT_SCOPE`,
  `KNOWLEDGE_SHARE_SCOPE_NOT_EXPLICIT`);
- `file` (or `file_name`) — an explicit file name, no pattern characters
  `*?[]{}` (`KNOWLEDGE_SHARE_WITHOUT_FILE`,
  `KNOWLEDGE_SHARE_FILE_NOT_EXPLICIT`);
- `recipient` (or `shared_with`) — a declared recipient, no wildcard
  (`KNOWLEDGE_SHARE_WITHOUT_RECIPIENT`,
  `KNOWLEDGE_SHARE_RECIPIENT_NOT_EXPLICIT`);
- `timestamp` (or `shared_at`) — valid ISO-8601 with a timezone, not in
  the future (`MISSING_TIMESTAMP`, `INVALID_TIMESTAMP`,
  `TIMESTAMP_IN_FUTURE`);
- `state`/`status` — one of the declared states `shared`, `completed`,
  `confirmed` (`KNOWLEDGE_SHARE_WITHOUT_STATUS`,
  `KNOWLEDGE_SHARE_STATUS_NOT_DECLARED`).

Any literal secret anywhere in the document is `SECRET_LITERAL` and is
never printed: named fields are matched after stripping every
non-alphanumeric character and lowering, so `api_key`, `api-key`,
`apiKey` and `accessToken` all count; `Bearer …`, `sk-…` and `ghp_…`
patterns count too. Declared placeholders such as `[redacted]` are
exempt. Duplicate receipt ids are `DUPLICATE_RECEIPT_ID`, an empty
document is `MISSING_RECEIPT`, and duplicate JSON keys are rejected.

## Run

```text
python3 knowledge_share_receipt_guard.py samples/clean.json    # exit 0
python3 knowledge_share_receipt_guard.py samples/planted.json  # exit 1, 7 codes
python3 knowledge_share_receipt_guard.py samples/absent.json   # exit 2
python3 -m unittest test_knowledge_share_receipt_guard.py      # 26 tests
```

Output is JSON codes only; input text is never echoed.
Exit codes: 0 clean, 1 violations, 2 unreadable/invalid input.

## NOT TESTED

- BLOCKED: Muse 15 non-executor review, Leader acceptance, gate I-00,
  merge, a real knowledge-share pipeline, and actor/scope/file/recipient
  truth against a production record.
- NOT DONE YET: CI wiring at merge.
