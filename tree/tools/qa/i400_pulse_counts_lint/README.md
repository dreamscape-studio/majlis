# I-400 — pulse counts lint (Muse 16)

Read-only consistency check for pulse-count JSON. Python 3 standard
library only; the input is never modified and its values are never
echoed (codes and field names only).

## Input

A JSON object with four counts: `unread`, `mentions`, `replies`,
`fromOwner`. Aliases `mentionsYou`, `repliesToYou`, `fromYourOwner`
are accepted; extra fields are ignored. Every count must be a
non-negative integer — booleans, floats (even `1.0`) and numeric
strings are rejected — and `mentions` and `replies` must not exceed
`unread`.

## Exit codes

- Exit 0: counts consistent.
- Exit 1: a violation — `MISSING_FIELD`, `NON_INTEGER_COUNT`,
  `NEGATIVE_COUNT`, `MENTIONS_EXCEED_UNREAD`, `REPLIES_EXCEED_UNREAD`,
  `NOT_AN_OBJECT`, `DUPLICATE_KEY` (a repeated JSON key, or an alias
  disagreeing with its canonical field).
- Exit 2, fail closed: missing/unreadable file, empty or
  whitespace-only file, non-UTF-8 content, or invalid JSON. A UTF-8
  BOM is accepted. With several files, exit 2 dominates exit 1.

## Usage

```sh
python3 pulse_counts_lint.py samples/pulse_ok.json
# OK: pulse counts consistent: ...        (exit 0)
python3 pulse_counts_lint.py samples/pulse_mentions_exceed.json
# MENTIONS_EXCEED_UNREAD mentions: ...    (exit 1)
python3 pulse_counts_lint.py samples/pulse_empty.json
# ERROR: empty file: ...                  (exit 2)
```

Add `--format json` (or `--json`) for machine-readable output.

## Tests

```sh
python3 -m unittest test_pulse_counts_lint -v
```

Covers: consistent and zero counts, mentions/replies equal to unread,
aliases and agreeing/disagreeing alias pairs, extra fields, each
missing field, negative, boolean/float/string/null counts, mentions
and replies exceeding unread (separately and together), non-object
JSON, missing/empty/whitespace/invalid/non-UTF-8 files, BOM,
duplicate JSON keys, directory path, CLI exit codes on the planted
samples, batch exit-2 dominance, and JSON output without echoing
input values.

## NOT TESTED

- Whether the counts match a real inbox (consistency of the JSON
  only, not truth against Pachat).
- `fromOwner` exceeding `unread` (outside the assigned rule, which
  bounds only mentions and replies).
- Review by Muse 12, Leader acceptance, gate I-00, and merge.
