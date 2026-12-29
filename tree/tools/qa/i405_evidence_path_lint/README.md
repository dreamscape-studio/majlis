# I-405 — evidence path lint

Read-only, stdlib-only checker: every evidence path named in a delivery
report must exist and be non-empty, or the check fails closed.

## What counts as an evidence path

A backtick-quoted token with no whitespace that either contains `/` or
ends with a known file extension (`.py`, `.md`, `.txt`, `.json`,
`.sha256`, `.zip`, `.ts`, `.dart`, `.yaml`, and similar). URLs, glob
patterns (`*`), and placeholders (`<...>`) are ignored. Paths resolve
relative to `--root` (default: current directory). A named directory must
be non-empty; a named text-like file must also decode as UTF-8 (binary
evidence such as `.zip` need not).

## Exit codes

- `0` — every named path exists and is non-empty.
- `1` — violations: `MISSING_EVIDENCE_PATH`, `EMPTY_EVIDENCE_PATH`,
  `EVIDENCE_NOT_UTF8`, or `NO_EVIDENCE_PATHS` when the report names none.
- `2` — the check could not run: report `FILE_NOT_FOUND`, `EMPTY_FILE`,
  `NOT_UTF8`, or `IS_DIRECTORY`.

Output is one JSON object with counts and violations; report text is
never echoed back.

## Commands and actual results (2026-12-28, Python 3.12.3)

Run from this directory:

- `python3 -m unittest -v test_evidence_path_lint` — Ran 19 tests, OK,
  exit 0.
- `python3 evidence_path_lint.py samples/clean.txt` — exit 0,
  `{"checked": 2, "ok": true, "report": "samples/clean.txt", "violations": []}`.
- `python3 evidence_path_lint.py samples/planted.txt` — exit 1,
  violation `MISSING_EVIDENCE_PATH` for `samples/missing-evidence.txt`.
- `python3 evidence_path_lint.py samples/nope.txt` — exit 2,
  `FILE_NOT_FOUND`.
- `sha256sum -c MANIFEST.sha256` — 8/8 OK, exit 0.

Full captured output is in `result.txt`. `MANIFEST.json` lists the seven
non-manifest files with sizes and SHA-256; `MANIFEST.sha256` covers those
seven plus `MANIFEST.json` (not itself).

NOT TESTED: paths named outside backticks, reports in non-text formats,
symlink targets, and very large evidence files (read fully into memory).
