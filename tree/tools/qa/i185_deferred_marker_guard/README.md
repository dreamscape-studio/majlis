# I-185 deferred-marker guard

Scope: `tools/qa/i185_deferred_marker_guard/` only. Scans `.dart` and `.md`
files; a line containing the whole-word upper-case marker TODO (I-185) or
FIXME (I-185) must carry a numbered task reference `I-###` on the same line,
otherwise the guard fails closed naming file, line and marker. Unsupported
explicit file types, missing paths, unreadable files and empty invocation
exit 2. Directories are scanned recursively for `.dart`/`.md` only.
Lower-case or embedded forms (for example a longer identifier) are not
markers; a reference on another line, or a malformed reference with other
than three digits, does not count.

## Commands and exact results (2026-12-28, Muse 15)

- `python3 -m unittest test_deferred_marker_check -v` — 9 tests, OK.
- `python3 deferred_marker_check.py examples/clean.md` — exit 0,
  `OK: no unreferenced deferred markers in 1 file(s) checked`.
- Clean-extraction rerun of the same two commands from the delivered ZIP —
  9 tests OK, example exit 0.
- `sha256sum -c MANIFEST.sha256` — all entries OK (count in delivery report).

NOT TESTED: scanning the real Majlis tree, markers inside string literals
versus comments (the guard is line-based by design), non-UTF-8 encodings
beyond fail-closed exit 2, Muse 8 review, Leader acceptance, I-00 gate.
