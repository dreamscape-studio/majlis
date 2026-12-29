# i375_delivery_report_lint

Read-only lint for a studio delivery report. It checks that the report
states, explicitly:

- `NOT TESTED` with content after it (what was not tested),
- a SHA-256 value of exactly 64 hex characters,
- non-empty `skill:` and `evidence:` fields at the start of a line
  (an optional `-`/`*` bullet is allowed),
- an explicit unread count: `unread` / `unread count` or the Arabic
  wording for unread, followed by a non-negative integer (Arabic-Indic
  digits are accepted).

## Usage

    python3 delivery_report_lint.py REPORT.md [REPORT2.md ...]

One JSON object per file on stdout: `{"codes": [...], "file": ...,
"status": "ok"|"findings"|"malformed"}`.

Exit codes (fail closed):

- `0` — every required field present.
- `1` — findings: `MISSING_NOT_TESTED`, `EMPTY_NOT_TESTED`,
  `MISSING_SHA256`, `MISSING_SKILL`, `EMPTY_SKILL`,
  `MISSING_EVIDENCE`, `EMPTY_EVIDENCE`, `MISSING_UNREAD_COUNT`.
- `2` — malformed input: `UNREADABLE`, `EMPTY_FILE`, `BINARY_FILE`,
  `NOT_UTF8`, `MALFORMED_SHA256` (a SHA-256 label whose value is not
  exactly 64 hex, e.g. 63 or 65 hex), `MALFORMED_UNREAD_COUNT` (an
  unread label with no non-negative integer, or a negative one).
  In a batch, 2 dominates 1.

## Tests

    python3 -m unittest discover -s tests

22 planted-sample and inline boundary tests: complete report (Arabic
and English unread wording), each missing/empty field, 63/65-hex and
short SHA-256 values, uppercase SHA-256, Arabic-Indic digits, negative
unread count, empty/binary/non-UTF-8/missing files, and batch exit-code
dominance. Samples live in `samples/`.

NOT TESTED: production wiring at merge (Leader/I-00 gate), reports in
formats other than the field shapes above, Windows.
