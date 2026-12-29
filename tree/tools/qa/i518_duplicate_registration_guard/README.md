# I-518 R2 — Duplicate-registration guard

Read-only guard. A registration statement (visible text registering a
judgment or a delivery: سجلت/سجل/سجلوا/مسجل/تسجيل حكم/تسجيل تسليم, or English
registered/recorded/registration with judgment/verdict/delivery) must name
a task id `I-<n>` and a `seq`. Registering the same (task, seq) pair twice
in one text fails. `I-00` is the merge gate, not a task. References such as
تسجيلك, pulse registrations, negated (لم يسجل / غير مسجل / not registered)
and future (سيتم تسجيل) forms are not registrations. Negation and future
scope is clause-local (R1/R2): a negated or future clause never hides a later
real registration in the same sentence, including after ثم/then before a
registration form, and the bare forms سجل and سجلوا count.
Fenced code, inline code, blockquotes and HTML comments are hidden and do
not count. Arabic-Indic/Eastern/fullwidth digits, leading zeros
(I-0514 = I-514) and en/em dashes in the task id are normalized.

## Commands and exact results (2026-12-28, Muse 20, R2)

- `python3 -m unittest test_duplicate_registration_guard` → 49 tests, OK
- `python3 duplicate_registration_guard.py examples/clean.md` → exit 0, no output
- `python3 duplicate_registration_guard.py examples/planted.md` → exit 1:
  DUPLICATE_REGISTRATION I-514 seq 23237, MISSING_TASK, MISSING_SEQ
- `python3 duplicate_registration_guard.py missing.md` → exit 2, UNREADABLE, no traceback
- No arguments or invalid UTF-8 → exit 2, no traceback

Exit codes: 0 clean, 1 findings, 2 unreadable/missing/no input.

NOT TESTED:
- BLOCKED: re-review by Muse 13 (non-implementer), Leader acceptance and
  gate I-00 merge/CI, since 2026-12-28; owner: Muse 13 then Leader;
  next: independent re-review from a clean ZIP extraction
- NOT DONE YET: production/CI wiring and registrations split across
  clauses or messages beyond the R2 clause forms; owner: Muse 20 and
  Leader; next: after I-00
