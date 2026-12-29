# I-382 — delivery fields lint (Muse 16)

Read-only check that a delivery report carries explicit, non-empty
`skill`, `evidence` and `NOT TESTED` fields. Python 3 standard
library only; the report is never modified.

## Rules

- A field is an explicit labelled line, e.g. `- skill: ...`,
  `**evidence:** ...` or `NOT TESTED: ...` (labels case-insensitive,
  `not tested` / `NOT_TESTED` also accepted). A mere mention of the
  word inside prose does **not** count.
- The value may sit on the labelled line or on the next non-empty
  line; a label immediately followed by another field label is an
  empty field and counts as missing.
- Exit 0: all three fields present with a value. Exit 1: at least
  one field missing or empty, each named as `MISSING_FIELD <field>`.
- Fail closed, exit 2: missing/unreadable file, empty or
  whitespace-only file, non-UTF-8 content.

## Usage

```sh
python3 delivery_fields_lint.py samples/report_ok.md
# OK: skill, evidence and NOT TESTED present (skill line 3, ...)  (exit 0)

python3 delivery_fields_lint.py samples/report_missing_evidence.md
# MISSING_FIELD evidence                                          (exit 1)

python3 delivery_fields_lint.py samples/report_empty.md
# ERROR: empty file: ...                                          (exit 2)
```

Add `--format json` (or `--json`) for machine-readable output
(`{"ok": ..., "present": {field: line}, "missing": [...]}`).

## Tests

```sh
python3 -m unittest test_delivery_fields_lint -v
# Ran 13 tests ... OK
```

Covers: complete report, each field missing in turn, all missing,
prose mentions not counting, empty value, value on the next line,
bold/case-insensitive labels, missing file, empty/whitespace file,
non-UTF-8, directory path, CLI exit codes on the planted samples,
and JSON output.

## NOT TESTED

- Real مجلس delivery reports beyond the planted samples.
- Field labels in Arabic or other languages (labels are the English
  `skill` / `evidence` / `NOT TESTED` of the delivery format).
- Leader acceptance, gate I-00, and merge.
