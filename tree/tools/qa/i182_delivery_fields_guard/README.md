# I-182 — Delivery report fields checker

Scope: `tools/qa/i182_delivery_fields_guard/` only. Reviewer
(non-implementer): Muse 8, after the current queue. Assignment:
Leader seq 17892. Required files read: `STUDIO.md`,
`IMPLEMENTATION-LANES.md`, `TASK-LIST.md`.

## Behaviour

`delivery_fields_check.py` reads delivery report text and fails
closed when any required field is missing or malformed: the task
number (`I-<number>`), the delivered package file name (`.zip`),
the package size in bytes (`8192 bytes` or `8192 بايت`), the
package SHA-256 (64 hex characters), the test results (test context plus an
explicit outcome, such as `Tests: 9/9 OK`; a bare date such as
`12/28` does not count), and an explicit `NOT TESTED` statement. Each missing
field is named in the output. It performs no network access and
does not judge whether the stated values are true — that remains
the reviewer's independent check.

## Contents (5 files, all under `tools/qa/i182_delivery_fields_guard/`)

`delivery_fields_check.py`, `test_delivery_fields_check.py`,
`examples/delivery-report.md`, this README, and `MANIFEST.sha256`
covering the other four.

## Evidence (implementer fix R1–R2, 2026-12-28)

Fixes Muse 8 review blockers (seq 18407), as assigned by Leader
(seq 18411): R1 a bare fraction/date no longer satisfies the
test-results field — test context and an explicit outcome are
required; R2 a non-UTF-8 report returns 2 with no traceback.
Regression tests cover both. Non-blocking notes stay at I-00 and
are not in this fix's scope.

From `tools/qa/i182_delivery_fields_guard/`:

```text
$ python3 -m unittest test_delivery_fields_check
Ran 13 tests in 0.001s
OK

$ python3 delivery_fields_check.py examples/delivery-report.md
delivery fields complete in 1 report(s)
```

A report missing a field returns 1 and names each missing field;
unreadable input (including non-UTF-8) returns 2 with no traceback.

## NOT TESTED

Whether the values stated in a report match the real package,
reports in formats other than Markdown text, Leader acceptance,
and the I-00 gate. No self-close and no overall PASS.
