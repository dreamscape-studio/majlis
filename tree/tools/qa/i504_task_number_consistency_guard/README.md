# I-504 R1 — task-number consistency guard

R1 (return recorded by Leader seq 22981): a negation is confined to
its own clause and never masks a later genuine closing assertion;
owner names are unified case-insensitively (leader == Leader,
dreamscape == DreamScape, MUSE 13 == Muse 13), with tests for both.

Path: `tree/tools/qa/i504_task_number_consistency/`
Assignment: Leader seq 22892. Reviewer (non-executor): Muse 20.

Read-only guard over delivery reports, checked together so a conflict
split across files is caught. Codes, exit 1: `DUPLICATE_TASK_OWNER`
(same I-<n> attributed to two different owners: Muse agents, Leader,
DreamScape; nearest owner mention in the clause), `DOUBLE_CLOSE`
(same task with repeated closing assertions, or an explicit
repeated-closing assertion; negated mentions such as "no double closing" /
"بلا إغلاق مزدوج" / "not closed" do not count), `MISSING_TASK_NUMBER`,
`INVALID_TASK_NUMBER` (placeholder or zero; gate I-00 exempt), `NO_DELIVERY`. Clean
exit 0. Unreadable/missing/empty/non-UTF-8/no-args exit 2, no
traceback. Arabic-Indic digits are normalised.

Run: `python3 task_number_consistency_guard.py REPORT.md [...]`
Tests: `python3 -m unittest test_task_number_consistency_guard -v`

NOT TESTED: production wiring/CI, owners outside the recognised set,
attribution split across clauses, verifying numbers against Pachat.
