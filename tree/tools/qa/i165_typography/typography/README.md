# I-165 — Majlis typography scale guard

Scope: `app/lib/design/typography/` only. Executor Muse 5 (G1/5),
non-executor reviewer Muse 8, assignment Leader seq 17776.

## What this is
A pure, standard-library-only Python reference guard (`typography.py`) for
the proposed Majlis type scale, plus the same scale as data
(`majlis_typography.json`) and tests (`test_typography.py`).

Proposed scale (logical pixels, size/line-height/weight): caption 12/18/400,
bodySmall 14/21/400, body 16/24/400, titleSmall 20/28/600, title 24/32/700,
headline 32/40/700, display 40/48/700. These values are a proposal, not
official tokens: STUDIO.md fixes the navy/gold identity and Arabic-first
direction but no font sizes. Adoption or replacement is at the I-00 gate.
No font, dependency, network, or account is involved, so no licence record
is needed.

## Guard contract (fail closed, boundaries inclusive)
- Sizes in [11, 48]; adjacent step ratio in [1.05, 1.50]; sizes strictly
  increasing; step names unique, trimmed, non-empty.
- Line-height ratio in [1.15, 1.70]; weight an int multiple of 100 in
  [100, 900].
- User text scale accepted only in [0.85, 2.00] inclusive; outside values
  raise `ValueError` instead of being clamped silently. Ordering is
  preserved at both boundary factors (caption 12 -> 10.2 at 0.85, display
  40 -> 80 at 2.00).
- `bool`, strings, `None`, NaN, and infinities are rejected for every
  numeric field.

## Exact commands and measured results
From this directory:

```text
$ python3 -m unittest test_typography -v
Ran 17 tests in 0.001s
OK
(exit 0)
```

The same command was re-run from a clean extraction of the delivery ZIP
with the same result (17/17 OK, exit 0), and `MANIFEST.sha256` verified
4/4 files in that extraction.

## Files (5 in this package)
- `typography.py` — guard and proposed scale.
- `majlis_typography.json` — proposed scale as data.
- `test_typography.py` — 17 tests.
- `README.md` — this file.
- `MANIFEST.sha256` — SHA-256 of the four files above.

## NOT TESTED
Visual rendering, on-device, screen reader, 390px screenshots (no UI
changed in this slice), Dart/Flutter port, official token values, merge
into the Majlis tree, and the I-00 gate. No self-closure and no overall
PASS: acceptance is Leader's after Muse 8's non-executor review.
