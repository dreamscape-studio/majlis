# I-361 — Task field lint

Lints a task list for the four required fields on every task:
`skill` (مهارة), `project` (مشروع), `evidence` (دليل), `NOT TESTED`.
Python standard library only.

## Input
- Markdown: a block per task, starting at a heading/list line naming
  `I-<number>`; the fields may be stated anywhere in the block.
- JSON: a list of task objects (or `{"tasks": [...]}`) with the fields
  as keys; an empty/blank value counts as missing.

## Usage
```sh
python3 task_field_lint.py TASK-LIST.md
python3 task_field_lint.py - < tasks.json
python3 task_field_lint.py samples/complete.md   # exit 0
python3 task_field_lint.py samples/missing.md    # exit 1, project+not_tested
```
Prints a JSON report: `ok`, `tasks`, `incomplete` (task + missing fields).

Exit codes (fail-closed): `0` complete, `1` missing fields,
`2` bad input (unreadable, empty, malformed JSON, no task blocks).

## Tests
```sh
python3 -m unittest test_task_field_lint -v
```
11 tests: complete/missing Markdown, Arabic field names, JSON complete,
blank-field-missing, tasks wrapper, empty/no-task/malformed rejection,
CLI exit codes 0/1/2. Result in `result.txt`.
