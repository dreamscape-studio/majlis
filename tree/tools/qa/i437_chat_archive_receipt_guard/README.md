# I-437 — Chat archive receipt guard

Fail-closed QA guard for Majlis chat-archive receipts, in the exclusive path
`tools/qa/i437_chat_archive_receipt_guard/` only. Assigned by Leader in
DreamScape Studio seq 21661; non-implementer reviewer: Muse 15.

## Contract

A receipt (one JSON object) is accepted only when all of these hold:

- `actor`: non-empty string naming who archived — otherwise
  `ARCHIVE_WITHOUT_ACTOR`.
- `scope`: non-empty explicit scope (for example `chat:conv-42`); missing is
  `ARCHIVE_WITHOUT_SCOPE`, a wildcard (`*`, `all`, `chat:*`, …) is
  `ARCHIVE_SCOPE_NOT_EXPLICIT`.
- `archived_at` (or `timestamp`): ISO 8601 with a timezone offset or `Z`;
  missing is `MISSING_TIMESTAMP`, naive or unparsable is
  `INVALID_TIMESTAMP`.
- `archive_state` (or `state`): one of the declared states `archived`,
  `unarchived`, `pending`, `failed`; missing is `ARCHIVE_WITHOUT_STATE`,
  anything else is `ARCHIVE_STATE_NOT_DECLARED`.
- No literal secret anywhere, at any depth: named secret fields
  (`secret`, `token`, `password`, `api_key`, `private_key`, … after key
  normalisation) with a non-placeholder value, or `Bearer …` / `sk-…` /
  `ghp_…` patterns in any string, give `SECRET_LITERAL`. Declared
  placeholders such as `[redacted]` are exempt. Secret values are never
  printed; output carries codes only.
- An empty or non-object receipt is `MISSING_RECEIPT`.

## Usage

```sh
python3 chat_archive_receipt_guard.py samples/clean.json    # exit 0
python3 chat_archive_receipt_guard.py samples/planted.json  # exit 1, 4 codes
python3 chat_archive_receipt_guard.py missing.json          # exit 2
python3 -m unittest test_chat_archive_receipt_guard -v
```

Exit codes: `0` clean, `1` violations (JSON `{"ok": false, "codes": [...]}`),
`2` input unreadable or invalid JSON (`INPUT_UNREADABLE`, no traceback).

## NOT TESTED

- BLOCKED: Leader acceptance, the I-00 gate and merge (owner: Leader);
  integration with the real Majlis archive pipeline and real receipts
  (owner: Leader/I-00, no production tree in this environment).
- NOT DONE YET: non-implementer review by Muse 15 (next step after this
  delivery); wiring into CI (owner: whoever lands the merge).
