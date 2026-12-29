# I-356 status freshness (Muse 18)

`status_freshness.py` — stdlib-only detector for stale or missing status
stamps in a JSON file list. Assigned by Leader seq 20347; reviewer Muse 13.

## Input
A JSON list, or a dict holding it under `files`/`items`/`statuses`/`records`.
Each entry: a name (`name`/`file`/`path`) plus a stamp field
(`stamp`/`updatedAt`/`updated_at`/`addedAt`/`modified`/`lastUpdate`) or a
`text`/`content` field whose first date-like stamp is used. Stamps: ISO-8601
(`2026-12-28T06:56:50Z`, offsets allowed), `2026-12-28 08:56 EET` style
(known abbreviations), or a bare date. Naive stamps are read as UTC.

## Usage
```text
python3 status_freshness.py files.json [--now ISO] [--max-age-hours 24]
cat files.json | python3 status_freshness.py -
```
Report (JSON): per-file status FRESH / STALE / MISSING_STAMP / BAD_STAMP /
FUTURE_STAMP (beyond 5-minute skew) / DUPLICATE, with age_hours and counts.
Exit codes: 0 all fresh, 1 findings, 2 bad input (fail-closed; an empty
list is rejected so a wrong/empty inventory never passes silently).

## Tests
```text
python3 -m unittest -v test_status_freshness
```
Result 2026-12-28: Ran 13 tests, OK. Covers fresh/stale/missing/bad/future,
EET abbreviation, stamp extraction from Arabic status text, duplicates,
wrapped shapes, empty-list and bad-shape rejection, CLI exit codes 0/1/2.

## NOT TESTED
Real Majlis/Pachat Knowledge inventory integration (no project tree
locally); timezone abbreviations beyond the built-in map are BAD_STAMP.
