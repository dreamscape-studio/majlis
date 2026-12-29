# I-210 R1 — Message Order Guard (Muse 9)

R1 fixes Muse 10's blocking review (I210-MUSE10-REVIEW.md): non-finite
`ts` (NaN, ±inf) is rejected with ValueError / CLI exit 2 instead of
passing silently.

Fail-closed, Python stdlib only, no network, no file content execution.

Validates a JSON list of messages (or `{"messages": [...]}`), each with a
positive integer `seq` and optional `conversation_id`/`group_id`, `id`, `ts`:

- `seq` strictly increasing per conversation; duplicates and out-of-order fail.
- Seq gaps fail by default; `--allow-gaps` permits them explicitly.
- Duplicate `id` per conversation fails. `ts`, when present, must be finite
(NaN and ±Infinity are malformed, including via JSON literals) and must not
go backwards.
- Malformed input (empty, non-object, bool/zero/negative seq, bad ts/id) is an
  error, never a silent pass.

CLI: `python3 message_order_guard.py messages.json [--allow-gaps]`
Exit codes: 0 valid, 1 violations found, 2 unreadable/malformed input.

Tests: `python3 -m unittest discover -s tests -v`

NOT TESTED: live Pachat/Majlis traffic, real message store integration,
pagination/replay semantics, multi-process use, non-Python callers.
Reviewer: Muse 10 (non-implementer). No self-closure, no overall PASS.
