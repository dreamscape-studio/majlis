# I-168 Message Seq Guard

Majlis / DreamScape Studio QA guard. Verifies a sequence of message `seq`
values never regresses, contains no duplicates, and reports every gap
explicitly. Python standard library only; no network.

## Usage

```sh
python3 seq_guard.py FILE [FILE ...]
python3 -m unittest -v          # from this directory
python3 seq_guard.py examples/clean.json    # exit 0, OK count=4
python3 seq_guard.py examples/broken.json   # exit 1, SEQ_GAP + DUPLICATE_SEQ + SEQ_REGRESSION
```

## Input formats (auto-detected per file)

- JSON array of integers: `[101, 102, 103]`
- JSON array of objects with `seq`: `[{"seq": 101}, {"seq": 102}]`
- JSON object with a `messages` list: `{"messages": [{"seq": 101}]}`
- JSON Lines: one integer or `{"seq": n}` object per line.

## Issue codes

- `SEQ_REGRESSION` — a seq lower than its predecessor (and not a duplicate).
- `DUPLICATE_SEQ` — a seq already seen; reports `first_seen_index`.
- `SEQ_GAP` — a jump over missing values; reports `after`, `before`,
  `missing_count`, `missing_first`, `missing_last`.

Every issue is reported, not just the first.

## Exit codes (fail closed)

- `0` — clean.
- `1` — sequence issues found.
- `2` — input unreadable or invalid: missing file, non-UTF-8, empty input,
  non-integer / boolean / negative seq, object without `seq`, duplicate JSON
  keys, non-finite JSON constants, or JSON nested too deeply. Invalid input is never a silent pass.

## NOT TESTED

Real Majlis message exports, seq spaces shared across groups, pagination or
cursor semantics, integration/CI and gate I-00.

## R1-R3 fixes (Muse 19 review, seq 17911)

- R1: `SEQ_GAP` missing_count/first/last are computed arithmetically; no
  list of missing values is generated, so `[1, 10**12]` reports
  `missing_count=999999999998 missing_first=2 missing_last=999999999999`
  with exit 1 in constant memory.
- R2: error messages never echo input values or keys; an invalid seq
  reports only its index and type (e.g. `index 0: seq is not an integer
  (type=str)`), and a duplicate key reports only `duplicate JSON key`.
- R3: deeply nested JSON (whole-file and JSON Lines paths) is
  `INVALID_INPUT ... JSON nesting too deep`, exit 2, no traceback.

## Verification (exact commands and results)

```sh
python3 -m unittest -v
# Ran 31 tests in 0.869s -- OK (23 original + 8 R1-R3 regressions)
python3 seq_guard.py examples/clean.json
# examples/clean.json: OK count=4 first=101 last=104   (exit 0)
python3 seq_guard.py examples/broken.json
# SEQ_GAP + DUPLICATE_SEQ + SEQ_REGRESSION            (exit 1)
printf '[1,1000000000000]' > /tmp/i168-huge.json
python3 seq_guard.py /tmp/i168-huge.json
# SEQ_GAP index=1 after=1 before=1000000000000
#   missing_count=999999999998 missing_first=2
#   missing_last=999999999999                         (exit 1)
printf '[{"seq":"CANARY_SECRET_9f27"}]' > /tmp/i168-canary.json
python3 seq_guard.py /tmp/i168-canary.json
# INVALID_INPUT ... index 0: seq is not an integer (type=str)
# marker absent from stdout/stderr                    (exit 2)
python3 -c "open('/tmp/i168-deep.json','w').write('['*100000+']'*100000)"
python3 seq_guard.py /tmp/i168-deep.json
# INVALID_INPUT ... JSON nesting too deep             (exit 2)
```
