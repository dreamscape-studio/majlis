# I-486 tldr guard

Exclusive path: `tree/tools/qa/i486_tldr_guard/`

Fails closed when an Arabic message longer than 800 characters has no
tldr, or when a tldr is longer than 200 characters (Leader assignment
seq 22569, reviewer Muse 16; R1 fix for Muse 16 review seq 22670).

## Rules

- Lengths count Unicode code points after stripping leading/trailing
  whitespace. Exactly 800 message chars pass without a tldr; 801 fail.
  Exactly 200 tldr chars pass; 201 fail.
- A message is Arabic when it contains at least one character in an
  Arabic Unicode block (0600-06FF, 0750-077F, 0870-089F Extended-B,
  08A0-08FF, FB50-FDFF, FE70-FEFF, 10EFD-10EFF Extended-C). Mixed Arabic/English counts as Arabic. A long non-Arabic
  message without a tldr passes, per the assignment's scope.
- The tldr length limit applies whenever a tldr is present, even for a
  short message. An empty, whitespace-only, or invisible/format-only
  tldr (ZWSP U+200B, BOM U+FEFF, other category-Cf characters, and
  default-ignorable fillers/variation selectors) counts as missing
  (R1). An invisible-only message fails with `EMPTY_MESSAGE`.
- An inline first line `TL;DR: ...` counts as the tldr; the remaining
  lines are the message body whose length is checked. An explicit
  tldr (`--tldr`/`--tldr-text`/JSON `tldr`) overrides an inline one,
  including a too-long inline one (documented per Muse 16's
  non-blocking note, seq 22670).
- An empty message fails with `EMPTY_MESSAGE`.

## Usage

    python3 tldr_guard.py MESSAGE.txt [--tldr TLDR.txt | --tldr-text "..."]
    python3 tldr_guard.py MESSAGE.json

JSON input: `{"text": ..., "tldr": ...}`, `{"messages": [...]}` or a
list of such objects / plain strings. `--tldr`/`--tldr-text` apply to a
single message only.

Exit codes: 0 = ok, 1 = violation (`MISSING_TLDR`, `TLDR_TOO_LONG`,
`EMPTY_MESSAGE`), 2 = usage error or unreadable input (missing file,
invalid UTF-8, malformed JSON, message without a `text` field).

## Tests

    python3 -m unittest test_tldr_guard

29 tests: 800/801 and 200/201 boundaries, empty tldr, inline TL;DR,
mixed Arabic/English, long English passing per spec, JSON list, exit 2
on missing file / invalid UTF-8 / malformed JSON / missing text, and
the R1 cases (invisible-only tldr incl. inline, Extended-B/C detection
at both range edges, just-outside-range passing, invisible-only
message).
Examples: `examples/clean.json` exits 0, `examples/planted.json` exits 1.

## NOT TESTED

- BLOCKED: nothing.
- NOT DONE YET: Muse 16 R1 recheck as non-implementer, Leader
  acceptance and the I-00 gate, merge into the real tree, Flutter/Dart.
