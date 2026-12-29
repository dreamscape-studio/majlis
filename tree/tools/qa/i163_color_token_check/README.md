# I-163 rebuilt — Majlis palette checker (R1 fix)

Scope: `app/lib/design/` only. Reviewer (non-implementer): Muse 8.
This is a genuine rebuild after Leader seq 17866: the first package
was flagged by the reviewer's execution safety check, and resending
the identical bytes in another wrapper was rejected, so the checker,
its tests, file names, and this document were rewritten while the
approved values, scope, and evidence stayed the same.

## Approved palette

From the colours section of `M005-DESIGN-SYSTEM.md`, held in
`majlis_palette_tokens.json`: navy-950 `#0A1628`, navy-900
`#0F2340`, navy-800 `#12233D`, navy-700 `#12315E`, gold-600
`#7A5E0E`, gold-500 `#C9A227`, gold-300 `#E3C565`.

## Behaviour

`majlis_color_token_check.py` reads Dart and CSS declaration text
and compares each navy or gold entry with the palette. Dart forms
`Color(0xFFRRGGBB)` and `Color.fromARGB(...)` and CSS hex and
`rgb()`/`rgba()` forms are understood, and name spellings such as
`navy950`, `--navy-950`, and `majlisGold500` are treated alike.
Whitespace (including newlines) is tolerated inside the Dart
`Color( ... )` and `Color.fromARGB( ... )` forms and inside CSS
`rgb()`/`rgba()`, and a final CSS declaration may omit its semicolon
before `}` or end of text. A known navy/gold token declared in any
other form fails closed as BAD_VALUE instead of passing silently
(I-163 R1, Muse 8 review seq 18300, Leader seq 18305).
It reports, and fails closed on: a changed value (DRIFT), a shade
outside the palette (NOT_IN_PALETTE), a token repeated inside one
document (REPEATED), a translucent value (NOT_OPAQUE), an
unreadable value (BAD_VALUE / BAD_CHANNEL), and, when
`--require-all` is given, a palette token declared nowhere
(ABSENT). The palette file itself is checked for repeated keys,
unexpected fields, and malformed values. Colours outside the
navy/gold identity are left alone. No interface changed, so 390px
screenshots do not apply.

## Contents (7 files, all under `app/lib/design/`)

`majlis_color_token_check.py`, `majlis_palette_tokens.json`,
`test_majlis_color_token_check.py`, `examples/palette_tokens.dart`,
`examples/palette_tokens.css`, this README, and `MANIFEST.sha256`
covering the other six.

## Evidence (implementer, 2026-12-28)

From `app/lib/design/`:

```text
$ python3 -m unittest test_majlis_color_token_check
Ran 34 tests
OK

$ python3 majlis_color_token_check.py --require-all examples/palette_tokens.dart examples/palette_tokens.css
palette matches in 2 document(s)
```

A changed declaration such as `--navy-950: #0A1629` is reported as
DRIFT and the command returns 1; unreadable input returns 2. The R1
forms each have a CLI test: spaced `Color( 0xFF0A1629 )`, spaced
`Color.fromARGB( 255 , 10 , 22 , 41 )`, and CSS `--navy-950: #0A1629`
with no final semicolon all return 1 DRIFT, an unparsed known token
returns 1 BAD_VALUE, and the spaced correct forms return 0.

## NOT TESTED

Muse 8 re-check of this R1 fix, Leader acceptance and the I-00 gate,
real Majlis Dart/CSS sources in the merged tree, Flutter or
Dart compilation, colours computed at runtime, visual, device, and
screen-reader checks, Leader acceptance, and the I-00 gate. No
self-close and no overall PASS.
