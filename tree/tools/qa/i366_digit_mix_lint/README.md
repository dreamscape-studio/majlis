# I-366 digit_mix_lint (tools/qa/i366_digit_mix_lint/)

Flags a single numeric value that mixes Western digits (0-9) with Eastern
Arabic digits (U+0660–U+0669, U+06F0–U+06F9). A value is a maximal run of
digits joined by single internal separators (`. , : / -`) between digits.

- `١٢٣` and `123` in separate values: clean (exit 0).
- `١٢3`, `12٣`, `١.2`, `٢٠٢٦-12-28`: violation (exit 1), reported as
  `source:line:column`.
- Missing, empty, or non-UTF-8 input: fail closed (exit 2).

Usage: `python3 digit_mix_lint.py [--format text|json] [file ...]`
(no file, or `-`, reads stdin). Tests: `python3 test_digit_mix_lint.py`
(planted boundary samples in `samples/clean.txt` and `samples/mixed.txt`).
No dependencies beyond Python 3 standard library.
