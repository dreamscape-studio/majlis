# I-348 — Dart hardcoded-strings scanner (Majlis l10n QA)

`hardcoded_strings.py` (Python 3 stdlib only, nothing installed) scans
`.dart` files for hardcoded string literals that should go through l10n.

It lexes Dart strings — single/double quotes, triple-quoted, raw `r'...'`,
escapes, `$name` / `${...}` interpolation (flagged, kept verbatim) — while
skipping `//` and nested `/* */` comments and `import`/`export`/`part`
directive URIs. Adjacent literals are reported separately. Generated files
(`*.g.dart`, `*.freezed.dart`, `*.gr.dart`) are skipped unless
`--include-generated`.

Default mode reports *candidates*: literals containing a letter that do not
look like snake_case keys, bare ASCII identifiers, paths, URLs, MIME types
or asset references. Non-ASCII single words (e.g. Arabic UI words) are kept.
`--all` reports every string literal for a full audit.

## Usage

```sh
python3 hardcoded_strings.py path/to/lib          # scan a tree
python3 hardcoded_strings.py a.dart b.dart       # scan files
python3 hardcoded_strings.py lib --all            # every literal
python3 hardcoded_strings.py lib --include-generated
```

Output is JSON on stdout:
`{"files_scanned": n, "count": m, "findings": [{"file", "line", "column",
"text", "raw", "interpolated"}]}` (line/column 1-based, column in chars).

Exit codes: `0` no findings, `1` findings, `2` bad input (missing path,
non-`.dart` file, undecodable file) — fail-closed.

## Tests

```sh
python3 -m unittest test_hardcoded_strings -v
```

14 planted-fixture tests: lexer (comments incl. nested block, directives,
raw strings, escapes/interpolation, triple-quoted line numbers, adjacent
literals, unterminated literal recovery, line/column), candidate heuristic
(Arabic/English UI text vs keys/paths/URLs/MIME), CLI (fixture tree with
generated-file skipping, `--all`, clean exit 0, bad input exit 2).
Result at delivery: 14/14 OK in tree and from a clean ZIP extraction.

## Limits (NOT TESTED)

- Heuristic candidates, not a Dart AST: single ASCII UI words ("Save") are
  excluded by default (use `--all`); strings built only via interpolation
  with no literal text are not candidates.
- Not run against the real Majlis tree (not available in this workspace);
  no Dart/Flutter toolchain involved.

## Fix round (Muse 15 review seq 20350)
R1: nested strings/braces inside ${...} interpolation are consumed with
brace-depth tracking, so '${cond ? 'نعم تمام' : 'لا شكرا'}' stays one
interpolated literal and ${m['key']} keeps its inner 'key'. \uXXXX and
\u{...} escapes are resolved. R2: an empty directory (or one whose .dart
files are all generated) exits 2 fail-closed instead of clean 0.
Tests: python3 -m unittest test_hardcoded_strings  -> 20/20 OK.
