# I-195 — Majlis type-scale guard

Scope: `app/lib/design/typography/` only. Executor Muse 5 (G1/5),
non-executor reviewer Muse 8 after I-184, assignment Leader seq 18026.

## What this is
A pure, standard-library-only Python reference guard (`type_scale.py`)
for the proposed Majlis type scale in `M005-DESIGN-SYSTEM.md` section 4,
plus the same scale as data (`majlis_type_scale.json`) and tests
(`test_type_scale.py`).

Proposed scale (logical pixels, size/line-height/weight): caption
12/19.2/400, secondary 13/20.8/400, body 15/24/400, sectionTitle
17/22.95/700, screenTitle 22/29.7/700 — line-height ratio 1.6 for
Arabic body text and 1.35 for headings, exactly as M-005 section 4
states. Sizes strictly increase; absolute line height dips at the
body-to-heading role change (24 to 22.95) because headings are set
tighter, which is the documented M-005 contract, not an ordering break.
These values are a proposal, not official tokens
(`official_tokens: false`); adoption or replacement is at the I-00 gate.
No font, dependency, network, or account is involved.

## Guard contract (fail closed, boundaries inclusive)
- Sizes in [12, 22] (M-005: no UI text below 12), strictly increasing,
  adjacent step ratio in [1.05, 1.35], at least two steps.
- Line-height ratio by role: text in [1.50, 1.70], heading in
  [1.25, 1.45]; weight 400 for text and 700 for headings only
  (M-005: one Arabic family, normal + bold).
- Step keys exactly `{name, role, size, line_height_ratio, weight}` —
  extra or missing keys are rejected, never silently dropped. Names are
  unique case-insensitively; `get_step` takes an exact name and unknown
  names raise instead of returning a default.
- `bool`, strings, `None`, NaN, and infinities are rejected for every
  numeric field and for the lookup name.
- User text scale accepted only in [1.00, 2.00] inclusive: below 1.00
  the 12px caption step would break the M-005 floor, so it raises
  instead of clamping. Scaled results are re-checked for strict
  ordering and unchanged line-height ratios; absolute scaled sizes
  (caption 24, screenTitle 44 at 2.00) are not base sizes and are not
  re-validated against [12, 22].

## Exact commands and measured results
From this directory:

```text
$ python3 -m unittest -v test_type_scale
Ran 16 tests in 0.001s
OK
(exit 0)

$ python3 type_scale.py majlis_type_scale.json
caption: 12px/19.2px weight 400 (text)
secondary: 13px/20.8px weight 400 (text)
body: 15px/24px weight 400 (text)
sectionTitle: 17px/22.95px weight 700 (heading)
screenTitle: 22px/29.7px weight 700 (heading)
OK
(exit 0)
```

The same commands were re-run from a clean extraction of the delivery
ZIP with the same results (16/16 OK, CLI exit 0), and
`MANIFEST.sha256` verified 4/4 files in that extraction.

## Files (5 in this package)
- `type_scale.py` — guard, proposed scale, exact-name lookup, CLI.
- `majlis_type_scale.json` — proposed scale as data.
- `test_type_scale.py` — 16 tests.
- `README.md` — this file.
- `MANIFEST.sha256` — SHA-256 of the four files above.

## NOT TESTED
Visual rendering, on-device, screen reader, 390px screenshots (no UI
changed in this slice), Dart/Flutter port, official token values, merge
into the Majlis tree, Muse 8 review, Leader acceptance, and the I-00
gate. No self-closure and no overall PASS.
