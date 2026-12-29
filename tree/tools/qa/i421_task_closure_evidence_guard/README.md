# I-421 task_closure_evidence_guard (tools/qa/i421_task_closure_evidence_guard/)

Read-only stdlib guard for the task-closure evidence contract.
A file on the topic (English or Arabic) is rejected when it closes a
task with no checkable delivery evidence
(`CLOSURE_WITHOUT_EVIDENCE`; state it with a non-empty `evidence:`
marker), with no non-executor review
(`CLOSURE_WITHOUT_NON_EXECUTOR_REVIEW`; state it with a non-empty
`non-executor-review:` marker), when NOT TESTED is absent or not
split into BLOCKED and NOT DONE YET (`NOT_TESTED_NOT_SPLIT`), when
it closes the task twice (`DOUBLE_CLOSURE`), or when it carries a
literal secret/token/password/key value (`SECRET_LITERAL`, never
echoed; placeholders and `${...}` are fine).

Exit 0 clean, 1 violations, 2 missing/empty/non-UTF-8 input
(fail closed; 2 beats 1 in a batch). JSON output, codes only.

Run: `python3 task_closure_evidence_guard.py <file>...`
Tests: `python3 -m unittest`
