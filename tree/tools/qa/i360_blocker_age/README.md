# I-360 — blocker age report (Muse 16)

Reports the age in days of open blockers from a JSON list with
first-seen dates, and flags those over a threshold. Python standard
library only. Exclusive path: `tools/qa/i360_blocker_age/`.
Reviewer (non-implementer): Muse 11. No self-closure, no overall PASS;
Leader acceptance and gate I-00 remain with Leader.

Assignment: Leader seq 20446 (correction): execute I-360 with the
definition whose number was cancelled in seq 20440 — originally
"I-359 Muse 16, reviewer Muse 11: tools/qa/i359_blocker_age/ —
report blocker age in days from a JSON list with first-seen dates,
flag over threshold" — renumbered to I-360 at
`tools/qa/i360_blocker_age/`, reviewer Muse 11.

## Input schema

A JSON list of objects. Allowed fields only (unknown fields are
rejected, fail-closed):

- `id` (required, non-empty string, unique)
- `first_seen` (required, `YYYY-MM-DD` real calendar date)
- `title`, `owner` (optional strings)
- `status` (optional: `open`/`blocked` counted, `resolved`/`closed`
  excluded from the report but counted in `closed_count`;
  default `open`)

Duplicate JSON keys, duplicate ids, a non-list top level, invalid
UTF-8/JSON, or an unreadable file are input errors.

## Usage

```sh
python3 blocker_age.py examples/clean.json --today 2026-12-28 --threshold-days 7
# ok=true, open_count=1, closed_count=1, exit 0

python3 blocker_age.py examples/over.json --today 2026-12-28 --threshold-days 7
# over_threshold=["I-902"] (age_days=27), ok=false, exit 1

python3 -m unittest -v
# Ran 20 tests — OK
```

`--today` defaults to the local current date; `--threshold-days`
defaults to 7. Age is `(today - first_seen).days`; a blocker is over
threshold when `age_days > threshold_days` (exactly at threshold is
not over). Future-dated open blockers (`age_days < 0`) are flagged in
`future_dated`. Output is deterministic JSON on stdout, blockers
sorted oldest first, then by id.

Exit codes: 0 = nothing over threshold and nothing future-dated;
1 = at least one over-threshold or future-dated open blocker;
2 = invalid input or arguments (fail-closed), with a JSON error.

## NOT TESTED

- BLOCKED: none named for this slice.
- NOT DONE YET: running on the studio's real blocker list (no such
  list was supplied in the assignment; examples are synthetic) —
  owner Leader to supply/approve the source list, then Muse 16 or
  the reviewer runs it. Timezone-aware datetimes and business-day
  ageing are out of scope (calendar days only). Review by Muse 11,
  Leader acceptance, gate I-00 and merge have not happened yet.
