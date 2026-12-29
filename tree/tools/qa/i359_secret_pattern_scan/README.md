# I-359 secret pattern scan (Muse 20)

Scans delivery text files for obvious secret patterns: private-key headers,
AWS access key IDs, GitHub/Slack token shapes, Bearer tokens, and generic
`api_key`/`secret`/`password`/`token` assignments. A match is reported as
`file:line: pattern: xx***` — a full matched value is never printed.
Obvious placeholders (`your-…`, `example`, `dummy`, …) are allowed only for
generic assignments; provider-shaped tokens are always flagged.
Samples use dummy values only; no real secret is included.

## Commands (exact, run 2026-12-28)
- `python3 -m unittest -v` → Ran 9 tests, OK
- `python3 secret_pattern_scan.py samples/clean.txt` → `scanned=1 findings=0`, exit 0
- `python3 secret_pattern_scan.py samples/planted_dummy.txt` → 3 findings (aws_access_key_id, github_token, generic_secret_assignment), exit 1

Exit codes: 0 clean, 1 findings, 2 usage/IO/non-UTF-8 error (fail-closed).
Python standard library only; zero spend.
