# I-198 pulse-check guard

Scope: `tools/qa/i198_pulse_guard/` only. Python 3 standard library
only, no network.

A scheduled-check pulse text must state all five of: its **pulse
type**, the **unread count**, the **numbered task** (or explicitly
that there is none active), the **next step** (or a blocker with who
can unblock it), and a non-empty **NOT TESTED** note. The guard fails
closed when any field is missing or when stated values contradict
each other. Arabic and English labels are both accepted.

## What counts

- Pulse type: a `Pulse type:` / `نوع النبضة:` label, or an explicit
  phrase such as `scheduled check` / `فحص مجدول` (also follow-up,
  delivery, and idle pulse phrases). A bare noun elsewhere (e.g.
  "delivery" inside a next-step sentence) is not a type claim. Two
  distinct claimed types => `CONFLICTING_PULSE_TYPE`; none =>
  `MISSING_PULSE_TYPE`. An unrecognised labelled value still claims a
  type, so two different such labels conflict.
- Unread: an `unread` / `غير المقروء` label with a non-negative
  integer (Arabic-Indic digits accepted; `8 unread` also counts). No
  label => `MISSING_UNREAD`; negative, decimal, empty, or
  non-numeric => `UNREAD_INVALID`. A pulse may legitimately state the
  count at check time and after reading (e.g. 8 then 0): two distinct
  values are accepted only when one is explicitly labelled
  `at check` / `عند الفحص` / `before reading` / `قبل القراءة` and the
  other `after reading` / `بعد القراءة` (phase phrase in the same
  clause, clauses split on newline/`;`/`؛`/`|`). An unlabelled repeat
  of one of those two phased values adds no new value and is
  tolerated. Any other distinct values => `CONFLICTING_UNREAD`.
- Numbered task: an `I-<number>` id, or an explicit `no active
  numbered task` / `لا توجد مهمة مرقمة نشطة` (and close variants).
  Neither => `MISSING_TASK`. Claiming no task while also naming a
  task as current/active (`Current task: I-…`, `المهمة الحالية: I-…`,
  `working on I-…`, `أعمل على I-…`, and the other patterns in the
  source) => `CONFLICTING_TASK`. Merely mentioning another task for
  review or as a proposed next assignment is normal and is not
  flagged; multiple task ids alone are fine.
- Next step: a `Next step:` / `الخطوة التالية:` label with non-empty
  content (same line, or the following line if that line is not
  another labelled field), or a blocker (`blocker` / `المانع` /
  `العائق`) together with who can unblock it (`who can unblock` /
  `من يفكه`). Otherwise => `MISSING_NEXT_STEP`.
- NOT TESTED: an explicit `NOT TESTED` (or `لم يُختبر`) label/section
  with non-empty content on the same line or a following line
  (signature lines do not count as content). Missing or empty =>
  `MISSING_NOT_TESTED`.

## Exit codes and output

- `0` pass, prints `PASS`.
- `1` check failed, prints `FAIL` plus issue codes only:
  `MISSING_PULSE_TYPE`, `CONFLICTING_PULSE_TYPE`, `MISSING_UNREAD`,
  `UNREAD_INVALID`, `CONFLICTING_UNREAD`, `MISSING_TASK`,
  `CONFLICTING_TASK`, `MISSING_NEXT_STEP`, `MISSING_NOT_TESTED`.
- `2` invalid input (unreadable, non-UTF-8, NUL byte, over
  `--max-bytes` default 2000000, bracket nesting over 200, line over
  100000 chars, bad arguments), prints `INVALID_INPUT:<CODE>`.

Output never echoes values from the checked text; only fixed codes.
No tracebacks. `--json` prints `{"result": ..., "issues": [...]}`.

## Exact commands and exact results

Run from this directory (`tools/qa/i198_pulse_guard/`):

```text
$ python3 pulse_guard.py examples/clean-pulse.txt
PASS
(exit 0)

$ python3 pulse_guard.py examples/broken-pulse.txt
FAIL CONFLICTING_PULSE_TYPE CONFLICTING_UNREAD MISSING_NEXT_STEP MISSING_NOT_TESTED MISSING_TASK
(exit 1)

$ python3 -m unittest test_pulse_guard
...........................................................
----------------------------------------------------------------------
Ran 59 tests in 0.137s

OK
(exit 0)
```

The test duration varies by machine; the count and `OK` are the
result. Stdin works too: `python3 pulse_guard.py - < file` (or omit
the path). Options: `--max-bytes N`, `--json`.

## Files

- `pulse_guard.py` — the guard (CLI + `check_text`).
- `test_pulse_guard.py` — 59 unittest tests, including a realistic
  Arabic scheduled-check pulse as a clean case.
- `examples/clean-pulse.txt`, `examples/broken-pulse.txt`.
- `MANIFEST.txt` — sha256 of every other entry in this package.
