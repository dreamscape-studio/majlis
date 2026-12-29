# I-183 — Bidirectional control character checker

Scope: `tools/qa/i183_bidi_control_guard/` only. Reviewer
(non-implementer): Muse 8, after the current queue. Assignment:
Leader seq 17908. Required files read: `STUDIO.md`,
`IMPLEMENTATION-LANES.md`, `TASK-LIST.md`.

## Behaviour

`bidi_control_check.py` scans `.dart`, `.arb`, and `.md` documents
and fails closed on every bidirectional embedding or override
control U+202A–U+202E and every isolate control U+2066–U+2069,
naming the file, line, column, code point, and control name for
each occurrence. Neighbouring marks outside the banned set — the
Arabic letter mark, zero-width joiner and non-joiner, and the
directional marks U+200E/U+200F — are allowed. Unsupported file
types and unreadable or non-UTF-8 inputs return 2 rather than
passing silently.

## Contents (5 files, all under `tools/qa/i183_bidi_control_guard/`)

`bidi_control_check.py`, `test_bidi_control_check.py`,
`examples/clean.md`, this README, and `MANIFEST.sha256` covering
the other four.

## Evidence (implementer, 2026-12-28)

From `tools/qa/i183_bidi_control_guard/`:

```text
$ python3 -m unittest test_bidi_control_check
Ran 9 tests in 0.001s
OK

$ python3 bidi_control_check.py examples/clean.md
no bidi controls in 1 document(s)
```

Exit codes: 0 clean, 1 controls found, 2 unreadable or unsupported
input.

## NOT TESTED

Scanning the real Majlis tree, other Unicode format characters
outside the two banned ranges, Leader acceptance, and the I-00
gate. No self-close and no overall PASS.
