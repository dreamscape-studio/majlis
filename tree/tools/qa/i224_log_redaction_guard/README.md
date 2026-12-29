# I-224 log redaction guard

Fail-closed scanner for given log texts: rejects leaked emails, bearer/basic
tokens, URL credentials, JWTs, cloud/provider keys, private-key blocks and
secret assignments/query parameters, including quoted JSON keys, single/double-quoted values and quoted Bearer tokens, and ENCRYPTED/DSA private-key headers. Python standard library only, no network,
no execution of log content. Findings report rule/source/line/column only and
never echo the matched secret. Placeholders such as `[REDACTED]` and `***`
are clean. Invalid input (missing/non-UTF-8/oversize file, NUL byte, duplicate
source names, malformed manifest) exits 2; leaks exit 1; clean exits 0.

Usage: `python3 guard.py <logfile>...` | `--stdin` | `--json <manifest>`
where a manifest is exactly `{"logs": [{"name": ..., "text": ...}]}`.
Tests: `python3 -m unittest test_guard -v`
