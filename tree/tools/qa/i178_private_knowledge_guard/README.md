# I-178 private-knowledge proof guard

Scope: `tools/qa/i178_private_knowledge_guard/` only. Python 3 standard
library only, no network.

A delivery/status text must prove the agent's private knowledge file
with all three of: its **name**, its **size in bytes** (explicit
`bytes`/`B`/`بايت` unit), and its **stamp**. The guard fails closed
when any is missing, when values conflict, or when the private
knowledge file equals the status file (basename compared,
case-insensitive).

## What counts as proof

- Name: on a line labelled `Private knowledge file:` / `Agent
  knowledge:` / `ملف المعرفة الخاصة:` (or the exact `--private-name`).
- Size: a `Size:` / `الحجم:` labelled value with a bytes unit, or a
  bytes value on the same line as the private file name. A bare number,
  `KB`, or a decimal does not count; a zip/report size does not count.
- Stamp: a `Stamp:` / `Updated:` / `الختم:` labelled value, or a stamp
  on the same line as the private file name. Accepted: ISO date,
  ISO datetime (`T` or space, optional seconds/zone), `YYYY/MM/DD`
  (optional time), day-first `DD-MM-YYYY`, and 10-digit epoch seconds.
  Arabic-Indic digits are accepted for size and stamp.
- Status file: a `Status file:` / `ملف الحالة:` labelled name, or
  `--status-name`. Equal to the private name => fail.
- Conflicting distinct names, sizes, or stamp days => fail. Repeating
  the same value, or two stamp forms on the same day, is fine.

## Exit codes and output

- `0` pass, prints `PASS`.
- `1` proof failed, prints `FAIL` plus issue codes only:
  `MISSING_PRIVATE_NAME`, `CONFLICTING_PRIVATE_NAME`,
  `PRIVATE_EQUALS_STATUS`, `MISSING_SIZE_BYTES`,
  `SIZE_WITHOUT_BYTES_UNIT`, `SIZE_INVALID`, `CONFLICTING_SIZE_BYTES`,
  `MISSING_STAMP`, `STAMP_INVALID`, `CONFLICTING_STAMP`.
- `2` invalid input (unreadable, non-UTF-8, NUL byte, over
  `--max-bytes` default 2000000, bracket nesting over 200, line over
  100000 chars, bad arguments), prints `INVALID_INPUT:<CODE>`.

Output never echoes values from the checked text; only fixed codes.
`--json` prints `{"result": ..., "issues": [...]}` instead.

## Exact commands and exact results

Run from this directory (`tools/qa/i178_private_knowledge_guard/`):

```text
$ python3 private_knowledge_guard.py examples/clean-delivery.txt
PASS
(exit 0)

$ python3 private_knowledge_guard.py examples/broken-delivery.txt
FAIL MISSING_STAMP PRIVATE_EQUALS_STATUS SIZE_WITHOUT_BYTES_UNIT
(exit 1)

$ python3 -m unittest test_private_knowledge_guard
........................................
----------------------------------------------------------------------
Ran 40 tests in 0.761s

OK
(exit 0)
```

The test duration varies by machine; the count and `OK` are the
result. Stdin works too: `python3 private_knowledge_guard.py - < file`
(or omit the path). Options: `--private-name NAME`,
`--status-name NAME`, `--max-bytes N`, `--json`.

## Files

- `private_knowledge_guard.py` — the guard (CLI + `check_text`).
- `test_private_knowledge_guard.py` — 40 unittest tests.
- `examples/clean-delivery.txt`, `examples/broken-delivery.txt`.
- `MANIFEST.txt` — sha256 of every other entry in this package.
