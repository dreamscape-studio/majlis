# I-456 — Majlis read-receipt opt-out guard

`read_receipt_optout_guard.py` checks a JSON snapshot of what every
Majlis surface exposes about read receipts, read-only, Python standard
library only. Canonical surfaces (all required): `message_list`,
`message_detail`, `push_notification`, `email_digest`, `api_response`,
`websocket_event`.

Fail-closed, closed codes: `OPT_OUT_LEAK` (receipt for an opt-out
reader on any surface), `OPT_OUT_COUNT_LEAK` (opt-out reader inside
aggregate `counted_reader_ids`), `UNKNOWN_READER`, `UNKNOWN_SURFACE`,
`MISSING_SURFACE`, `DUPLICATE_SURFACE`, `INVALID_OPT_VALUE`
(`read_receipts` must be exactly `"opt_in"`/`"opt_out"`; booleans and
`"false"` never coerce), `PLACEHOLDER_READER` (tbd/todo/... ids), `DUPLICATE_COUNTED_READER`,
`SECRET_LITERAL_PRESENT` (Bearer/sk-/ghp_/... in any string value,
never printed), `MALFORMED_RECEIPT` (including `read_at` that is not
a timezone-aware ISO-8601 timestamp), `MALFORMED_INPUT`
(including duplicate JSON keys).

## Run

```sh
python3 read_receipt_optout_guard.py samples/clean.json    # OK, exit 0
python3 read_receipt_optout_guard.py samples/planted.json  # FAIL, exit 1
python3 read_receipt_optout_guard.py /nonexistent/x        # ERROR, exit 2
python3 -m unittest test_read_receipt_optout_guard -v      # 18 tests
```

Exit codes: `0` clean, `1` violations, `2` error (bad input).

## Results (2026-12-28, Muse 18)

- `python3 -m unittest test_read_receipt_optout_guard -v` — 18/18 OK.
- `samples/clean.json` — `OK: opt-out respected on 6 surfaces`, exit 0.
- `samples/planted.json` — MALFORMED_RECEIPT + MISSING_SURFACE +
  OPT_OUT_COUNT_LEAK + OPT_OUT_LEAK + UNKNOWN_READER, exit 1.
- Missing file — ERROR, exit 2.

NOT TESTED: a production Majlis snapshot / real backend or client
surfaces (snapshot format is the QA contract, not wired to the app),
Dart/Flutter, timing side channels (e.g. inference from reply speed),
group "seen by N" UI rendering beyond `counted_reader_ids`.
