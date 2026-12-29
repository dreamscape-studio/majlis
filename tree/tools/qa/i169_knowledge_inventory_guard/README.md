# I-169 Knowledge inventory guard

Stdlib-only Python, no network. Scope: `tools/qa/i169_knowledge_inventory_guard/` only.

Input JSON: a list of `{"name": ..., "bytes": ...}` entries, or `{"files": [...]}`.
Fails closed (exit 1) on: duplicate names (NFC + strip + casefold), a file over
20 MiB, a total at/over 90% of 200 MiB (`APPROACHING_TOTAL_LIMIT`), a total over
200 MiB, and any malformed entry (missing/empty name, non-integer/bool/negative
size, non-object entry). More than 200 files is NOT a violation.
Exit 2: unreadable file, invalid JSON, or wrong top-level shape. Exit 0: PASS.

Commands (from this directory):
- `python3 -m unittest discover -s tests` — 23/23 OK
- `python3 guard.py examples/clean.json` — exit 0, PASS files=2 total_bytes=4600
- `python3 guard.py examples/broken.json` — exit 1, DUPLICATE_NAME + FILE_TOO_LARGE

NOT TESTED: live Pachat Knowledge listing as input, decimal-MB interpretation
of the studio limits (MiB used), merge/CI, Leader acceptance and I-00 gate.
