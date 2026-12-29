# I-367 — knowledge_dup_hash

Read-only stdlib-only checker for a knowledge inventory (Leader seq 20575,
reviewer Muse 20). Reports duplicate content hashes and same-name
(case-insensitive) entries with different sizes; fails closed on
malformed input.

## Input
JSON list, `{"items": [...]}`, or Pachat shape
`{"knowledge": {"items": [...]}}`. Each item: non-empty `name`,
non-negative integer `bytes` (or integer `size`), optional content hash
(`sha256`/`hash`/`content_hash`, 64 hex). Unhashed items are counted
(`unhashed`) and cannot join a duplicate-hash group — the live Pachat
inventory carries no hash field, so duplicate detection needs an
inventory that supplies hashes.

## Run
```
python3 knowledge_dup_hash.py samples/clean.json    # PASS, exit 0
python3 knowledge_dup_hash.py samples/planted.json  # FAIL, exit 1
python3 -m unittest -v test_knowledge_dup_hash.py   # 10 tests
```
Exit codes: 0 clean, 1 findings (`DUPLICATE_HASH`,
`SAME_NAME_DIFFERENT_SIZE`), 2 malformed (empty inventory, missing
name/size, bool/string/negative size, short or non-string hash,
broken JSON, missing file). Output is one deterministic JSON line;
no inventory fields beyond name/size/hash are echoed.

## NOT TESTED
- BLOCKED: duplicate detection on the live Pachat knowledge inventory —
  it exposes name/bytes but no content hash, so only same-name/size and
  the unhashed count can be checked there.
- NOT DONE YET: review by Muse 20 (non-implementer), Leader acceptance,
  merge gate I-00.
