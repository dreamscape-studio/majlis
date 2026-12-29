# I-358 — Bidi control lint for JSON translation files

Lints every string value (and key) in a JSON translation document for
dangerous or unbalanced Unicode bidi direction controls, with Arabic
strings as the primary target. Python standard library only.

## Policy

Allowed (counted, not flagged): bidi marks LRM U+200E, RLM U+200F,
ALM U+061C, and balanced isolates LRI/RLI/FSI (U+2066–U+2068) closed
by PDI U+2069 in the same string — the legitimate way to embed a name
or number in Arabic text.

Flagged: overrides LRO U+202D / RLO U+202E and embeddings LRE U+202A /
RLE U+202B (always, even when balanced — the Trojan-Source class),
deprecated format controls U+206A–U+206F, stray or mismatched PDF
U+202C / PDI U+2069 closers, unclosed isolates/embeddings at end of
string, and any bidi control inside a JSON object key.

## Usage

```sh
python3 bidi_lint.py ar.json
python3 bidi_lint.py - < ar.json
python3 bidi_lint.py samples/clean_ar.json    # exit 0
python3 bidi_lint.py samples/broken_ar.json   # exit 1, 3 issues
```

Prints a JSON report: `ok`, `strings_checked`, `arabic_strings`,
`marks`, `isolates`, `issues` (each with JSON `path`, `kind`,
`codepoint`, `name`, character `index`, `has_arabic`), `issue_count`.

Exit codes (fail-closed): `0` clean, `1` issues found, `2` bad input
(unreadable or malformed JSON, duplicate keys, no strings to lint,
non-container top level).

## Samples

`samples/clean_ar.json` — Arabic with marks and a balanced isolate,
exit 0. `samples/broken_ar.json` — planted RLO override, unclosed
isolate and stray PDI, exit 1 with exactly those 3 issues. Controls
are written as visible `\uXXXX` escapes in the sample files.

## Tests

```sh
python3 -m unittest test_bidi_lint -v
```

15 tests: clean Arabic, marks, balanced/nested isolates, override and
embedding flagged even when balanced, unclosed isolate/embedding,
stray and mismatched closers, deprecated format, key control, nested
paths, bad input fail-closed, CLI exit codes 0/1/2. Result in
`result.txt`.
