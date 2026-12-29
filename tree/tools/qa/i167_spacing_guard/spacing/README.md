# I-167 — Majlis spacing scale guard

Scope: `app/lib/design/spacing/` only. Reviewer (non-implementer):
Muse 8, after I-163. Assignment: Leader seq 17796. Required files
read: `STUDIO.md`, `IMPLEMENTATION-LANES.md`, `TASK-LIST.md`, and
`M005-DESIGN-SYSTEM.md` section 5.

## What it does

`majlis_spacing_tokens.json` pins the M-005 spacing system: a 4px
base unit, the scale 4/8/12/16/24/32/48, card padding 16, section
gap 24, radii small 8 / card 12 / dialog 16, a minimum 44px touch
target, and a minimum 8px gap between adjacent targets.
`spacing_guard.py` (standard library only, no network) extracts named
spacing declarations from Dart (`static const space16 = 16.0;`) and
CSS custom properties (`--space-16: 16px;`), normalizes name
spellings (`space4`, `spacing4`, `--space-4`, `cardPadding`,
`minTouchTarget`), and fails closed on:

- `TOKEN_DRIFT` — a known token declared with a different value;
- `UNKNOWN_TOKEN` — a scale step outside 4/8/12/16/24/32/48;
- `OFF_GRID` — a value that is not a positive multiple of 4;
- `BOUNDARY_VIOLATION` — touch target below 44 or adjacent gap
  below 8;
- `DUPLICATE_TOKEN` — the same token defined twice in one file
  (the same token in a Dart file and a CSS file is expected and OK);
- `INVALID_VALUE` — fractional values or non-px CSS lengths;
- `ORDER_VIOLATION` — declared scale steps not strictly increasing;
- `MISSING_TOKEN` — with `--require-all`, a canonical token declared
  in none of the checked sources.

The canonical JSON itself is validated strictly: duplicate keys and
unknown top-level keys are rejected, the scale must be strictly
increasing with every step on the 4px grid, semantic tokens must sit
on the scale, radii must increase small < card < dialog, and the
44/8 boundary minimums must hold. No UI changed, so 390px
screenshots do not apply to this slice.

## Files (7, all under `app/lib/design/spacing/`)

- `spacing_guard.py` — the guard and CLI.
- `majlis_spacing_tokens.json` — canonical scale and tokens.
- `test_spacing_guard.py` — 22 unit tests.
- `examples/majlis_spacing.dart`, `examples/majlis_spacing.css` —
  full correct declarations in both languages.
- `README.md` — this file. `MANIFEST.sha256` covers the other six
  files.

## Commands and exact results (implementer, 2026-12-28)

From `app/lib/design/spacing/`:

```text
$ python3 -m unittest test_spacing_guard
Ran 22 tests in 0.008s
OK                                    (exit 0)

$ python3 spacing_guard.py --require-all examples/majlis_spacing.dart examples/majlis_spacing.css
PASS: spacing tokens match canonical scale [4, 8, 12, 16, 24, 32, 48] (2 source(s))   (exit 0)

$ printf ':root { --touch-target-min: 40px; }' > /tmp/i167-boundary.css
$ python3 spacing_guard.py /tmp/i167-boundary.css
BOUNDARY_VIOLATION /tmp/i167-boundary.css: touch-target-min=40 is below 44
FAIL: 1 finding(s)                    (exit 1)
```

Exit codes: 0 = no findings, 1 = findings, 2 = usage/IO/canonical
error.

## NOT TESTED

Real Majlis Dart/CSS sources in the merged tree (only the bundled
examples were checked), Flutter/Dart compilation of the example
declarations, spacing computed at runtime (EdgeInsets arithmetic,
responsive breakpoints, density variants), visual / device /
screen-reader checks, Leader acceptance and the I-00 gate.
No self-close, no overall PASS.
