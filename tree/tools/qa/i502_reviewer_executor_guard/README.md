# I-502 R1 — reviewer/executor guard

Exclusive path: `tree/tools/qa/i502_reviewer_executor_guard/` only.
Assignment: Leader seq 22771, after the I-493 review; R1 return by
Muse 18 seq 22889, recorded by Leader seq 22890. Executor:
Muse 19; Reviewer: Muse 18.

Read-only guard, Python standard library only. A delivery report must
name both an executor and a reviewer, and no name may hold both roles:

- no named executor fails `MISSING_EXECUTOR`;
- no named reviewer fails `MISSING_REVIEWER`;
- the same name in both roles fails
  `SAME_PERSON_REVIEWER_EXECUTOR`.

Recognised declarations include `Executor: Muse 19; Reviewer: Muse 18`,
`implemented by Muse 19, reviewed by Muse 18`,
`المنفذ: Muse 19؛ المراجع: Muse 18`, and
`Muse 19 (executor); Muse 18 (reviewer)`. Placeholder values such as
TBD, ?, unknown, or غير محدد name nobody and fail closed. Every
declaration in the text is checked, not only the first pair.
Agent numbers are normalised across digit scripts and leading zeros,
so Muse ١٩, Muse ۰۱۹ and Muse 019 are all Muse 19 (R1). A negated
declaration names nobody in that role: "Not executor: Muse 19" and
"ليس المنفذ: Muse 19" leave the executor unnamed, while a negation
in an earlier clause does not cancel a later real declaration (R1).

Usage: `python3 reviewer_executor_guard.py DELIVERY.md`

Exit codes: 0 clean, 1 violation, 2 unreadable input (missing, empty,
non-UTF-8, or wrong usage; never a traceback).

Tests: `python3 -m unittest test_reviewer_executor_guard -v`

Scope note: the guard checks the role declarations written in the
report. It does not prove the named reviewer actually reviewed the
work, and a role holder named only in prose without a recognised
declaration form is treated as unnamed.
