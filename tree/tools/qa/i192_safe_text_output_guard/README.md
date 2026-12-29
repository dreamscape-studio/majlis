# I-192 — Safe text output guard

A fail-closed guard for text that other guards/tools intend to print. It
rejects line-injection, ANSI escape and control/format characters in the
inspected text, so a hostile or corrupted guard output cannot inject extra
lines, terminal escape sequences, or invisible bidi/format characters into a
log, report, or terminal.

Exclusive scope of this slice: this directory only
(`tools/qa/i192_safe_text_output_guard/`). Standard-library Python only, no
network, no installation, and inspected content is never executed.

## Usage

```
python3 safe_text_output_guard.py [--format text|json] [--allow-tab] [--single-line] [FILE ...]
```

- With no `FILE`, input is read as bytes from stdin. A file argument of `-`
  also means stdin and may appear at most once (repeating it is exit 2).
- Each input is limited to 10 MiB; exceeding the limit is exit 2.
- A directory, a symbolic link, or any non-regular file is exit 2.
  Duplicate inputs (same resolved path) are exit 2.
- Input must be strict UTF-8; invalid UTF-8 is exit 2 with no traceback and
  no raw bytes echoed.
- An empty input (0 bytes) is an `EMPTY_INPUT` issue, exit 1 (fail closed).
- A final line without LF is allowed in normal mode.

### Flags

- `--format text` (default): one safe line per issue, then a summary line:
  `ISSUE <name>:<line>:<column> U+XXXX <category>` and
  `SUMMARY status=<clean|issues> inputs=N issues=M clean_inputs=K`.
  There is no cap on printed issues; the summary count is the true total.
- `--format json`: one JSON object with `status`, sanitised `inputs`,
  `issues` (each with `input`, 1-based `line`/`column`, `codepoint`
  `U+XXXX` or `null` for `EMPTY_INPUT`, `code`, `category`), and `summary`.
  Emitted with `ensure_ascii=True`.
- `--allow-tab`: allow TAB (U+0009). By default TAB is a `control` issue.
- `--single-line`: any LF other than one final LF at the very end of the
  input is a `line-injection` issue.

Input names are sanitised in every output (text, JSON, and stderr): any
control, format/bidi, line-separator, DEL/C1, surrogate or other category-C
character, and any backslash, is shown as a literal `\uXXXX` escape (or `\\`
for backslash). The guard therefore never emits a raw control/ANSI/CR
character of its own, even through a hostile file name. The raw offending
character and the raw input line are never printed.

## Issue categories

- `ansi-escape`: ESC (U+001B). Following CSI/OSC sequence characters are
  each reported individually if they are themselves control characters
  (e.g. BEL terminating an OSC), and are never printed raw.
- `line-injection`: CR (U+000D, including CRLF), NEL (U+0085), LS (U+2028),
  PS (U+2029), and non-final LF under `--single-line`.
- `control`: C0 controls U+0000–U+001F except LF (and TAB only with
  `--allow-tab`), DEL (U+007F), and C1 controls U+0080–U+009F except NEL
  (which is `line-injection`).
- `format/bidi`: U+00AD, U+061C, U+180E, U+200B, U+200E, U+200F,
  U+202A–U+202E, U+2060–U+2064, U+2066–U+2069, U+FEFF (including a BOM).
- `empty-input`: `EMPTY_INPUT` for a 0-byte input.

Explicitly allowed: U+200C ZERO WIDTH NON-JOINER (ZWNJ) and U+200D ZERO
WIDTH JOINER (ZWJ), so Arabic/Persian text and emoji ZWJ sequences stay
clean. Positions are 1-based line/column, lines split on LF only.

## Exit codes

- `0`: clean.
- `1`: issues found (including `EMPTY_INPUT`).
- `2`: usage error, input/read error, invalid UTF-8, or size-limit overflow.
  Errors go to stderr in the same safe format (JSON object when
  `--format json` was parsed), with no traceback.

## Examples (actual results)

Clean example (Arabic text with ZWNJ/ZWJ in `examples/clean.txt`):

```
$ python3 safe_text_output_guard.py examples/clean.txt
SUMMARY status=clean inputs=1 issues=0 clean_inputs=1
$ echo $?
0
```

Broken example, built with `printf` escape sequences in the shell command
(no broken file is shipped in this package):

```
$ printf 'ok\033[31mRED\033[0m\r\n' | python3 safe_text_output_guard.py
ISSUE <stdin>:1:3 U+001B ansi-escape
ISSUE <stdin>:1:11 U+001B ansi-escape
ISSUE <stdin>:1:15 U+000D line-injection
SUMMARY status=issues inputs=1 issues=3 clean_inputs=0
$ echo $?
1
```

## Tests (actual result)

```
$ python3 -m unittest test_safe_text_output_guard
.................................
----------------------------------------------------------------------
Ran 33 tests in 2.930s

OK
```

Coverage includes: clean Arabic with ZWNJ/ZWJ, ANSI CSI and OSC, CR and CRLF,
NEL/LS/PS, C0/C1/DEL, every listed format/bidi character, BOM, TAB by
default and with `--allow-tab`, `--single-line`, invalid UTF-8, empty input,
directory/symlink/duplicate inputs, the size limit (simulated with a small
injected limit, plus the 10 MiB default constant), stdin (`-` and implicit),
JSON output containing no raw ESC/CR, a control character in a file name
not leaking raw, and all three exit codes.

## Manifest

`MANIFEST.sha256` lists the SHA-256 of every other file in this package,
with paths relative to this directory (the slice root). Verify from this
directory:

```
$ sha256sum -c MANIFEST.sha256
```

## Limits and NOT TESTED

- NOT TESTED: real مجلس guard outputs (no live guard output was fed to this
  tool), CI integration, and behaviour under concurrent modification of an
  input file while it is being read (a size/type re-check after open is done,
  but no locking).
- Semantic terminal sequences without ESC do not exist for OSC 8 hyperlinks
  or CSI (both require ESC, which is always rejected); other terminal
  features keyed on plain text are out of scope.
- Unassigned and private-use Unicode code points are allowed (only the
  listed categories are rejected); homoglyph/confusable detection, overlong
  line length, and trailing-whitespace policy are out of scope.
- The 10 MiB limit was verified with a simulated small limit in tests, not
  with a real 10 MiB file.
- Column counting is per Unicode code point, not per grapheme cluster or
  terminal cell width.
