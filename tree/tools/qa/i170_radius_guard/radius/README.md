# I-170 — Majlis corner-radius scale guard

Scope: `app/lib/design/radius/` only, per Leader's correction in
seq 17824 (the original typography scope overlapped I-165 and was
not executed there). Reviewer (non-implementer): Muse 8, after
I-167; Muse 8 returned it with blockers R1-R2 (seq 18160) and Leader
assigned the fix in the same scope (seq 18166), applied here. Required files read: `STUDIO.md`, `IMPLEMENTATION-LANES.md`,
`TASK-LIST.md`, and `M005-DESIGN-SYSTEM.md` section 5.

## What it does

`majlis_radius_tokens.json` pins the M-005 radii: 8 for small
elements, 12 for cards, 16 for dialogs, and a full circle for
badges and avatars. `radius_guard.py` (standard library only, no
network) extracts named radius declarations from Dart
(`static const radiusCard = 12.0;`, `radiusFull = double.infinity;`)
and CSS custom properties (`--radius-card: 12px;`,
`--radius-full: 9999px;` or `50%`), normalizes name spellings, and
fails closed on:

- `TOKEN_DRIFT` — a radius differing from canonical, including a
  `radius-full` that is not a full-circle spelling and a value with
  more than six significant digits (parsed textually, so a 400- or
  5000-digit value is a clean finding, never a traceback);
- `UNKNOWN_TOKEN` — a radius-like name outside the scale
  (`radiusHuge`, `--radius-huge`, `majlisRadiusHuge`, `hugeRadius`);
  generic property names (`borderRadius`, `--border-radius`,
  `borderTopLeftRadius`, `cornerRadius`) and a bare `radius` are not
  scale tokens and stay ignored;
- `BOUNDARY_VIOLATION` — a negative radius;
- `DUPLICATE_TOKEN` — the same token defined twice in one file
  (the same token in a Dart file and a CSS file is expected and OK);
- `INVALID_VALUE` — fractional values or non-px CSS lengths;
- `ORDER_VIOLATION` — declared radii not strictly increasing
  small < card < dialog;
- `MISSING_TOKEN` — with `--require-all`, a canonical token declared
  in none of the checked sources.

The canonical JSON itself is validated strictly: duplicate keys and
unknown top-level keys are rejected, the scale is exactly
[8, 12, 16], the token set is exact, and `radius-full` stays the
full-circle token. No UI changed, so 390px screenshots do not apply
to this slice.

## Files (7, all under `app/lib/design/radius/`)

- `radius_guard.py` — the guard and CLI.
- `majlis_radius_tokens.json` — canonical scale and tokens.
- `test_radius_guard.py` — 31 unit tests.
- `examples/majlis_radius.dart`, `examples/majlis_radius.css` —
  full correct declarations in both languages.
- `README.md` — this file. `MANIFEST.sha256` covers the other six
  files.

## Commands and exact results (implementer, 2026-12-28)

From `app/lib/design/radius/`:

```text
$ python3 -m unittest test_radius_guard
Ran 31 tests in 0.007s
OK                                    (exit 0)

$ python3 radius_guard.py --require-all examples/majlis_radius.dart examples/majlis_radius.css
PASS: radius tokens match canonical scale [8, 12, 16] + full (2 source(s))   (exit 0)

$ printf ':root { --radius-dialog: 20px; }' > /tmp/i170-drift.css
$ python3 radius_guard.py /tmp/i170-drift.css
TOKEN_DRIFT /tmp/i170-drift.css: radius-dialog=20, canonical is 16
FAIL: 1 finding(s)                    (exit 1)

$ printf ':root { --radius-huge: 24px; }' > /tmp/i170-unknown.css
$ python3 radius_guard.py /tmp/i170-unknown.css
UNKNOWN_TOKEN /tmp/i170-unknown.css: radius-huge is not a Majlis radius token
FAIL: 1 finding(s)                    (exit 1)
```

Exit codes: 0 = no findings, 1 = findings, 2 = usage/IO/canonical
error.

## NOT TESTED

Real Majlis Dart/CSS sources in the merged tree (only the bundled
examples were checked), Flutter/Dart compilation, per-corner radii
and `BorderRadius` composition (including non-numeric Dart right-hand
sides such as `BorderRadius.circular(24)`), declarations inside
comments/strings, visual / device / screen-reader checks, Muse 8
re-check, Leader acceptance and the I-00 gate. No self-close, no
overall PASS.
