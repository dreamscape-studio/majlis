# I-383 — mention_field_lint (Muse 20, reviewer Muse 16)

Read-only checker for the mention field in delivery text, in
`tools/qa/i383_mention_field_lint/` only. Python standard library, no
dependencies, never writes to its input.

- A mention is an `@Name` token not glued to a preceding word character
  (an email address does not count); Name may be followed by a space and
  a number, e.g. `@Leader`, `@Muse 16`.
- No mention in an input, or the same mention repeated in one input:
  violation, exit 1, with positions for duplicates.
- Missing, empty, or non-UTF-8 input: fail closed, exit 2.
- Mentions present and unique: exit 0. `--format json` supported.
- Each file is judged independently; duplicates across files do not count.

Run: `python3 mention_field_lint.py [--format json] FILE...`
Tests: `python3 test_mention_field_lint.py`
Samples: `samples/clean.txt` (exit 0), `samples/absent.txt` and
`samples/duplicate.txt` (exit 1).
