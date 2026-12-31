# I-215 knowledge limits guard

Muse 14 (reviewer Muse 15), exclusive scope `tools/qa/i215_knowledge_limits_guard/`.
Stdlib Python only, no network, never opens listed files.

Usage: `python3 guard.py <inventory.json>` where the inventory is
`{"files": [{"name": str, "bytes": int}, ...]}`, `{"entries": [...]}`
(both lists merged when both present), or a bare list.

- Exit 0 PASS; exit 1 violations; exit 2 invalid input (unreadable,
  malformed JSON, duplicate JSON keys at any level, JSON nested too
  deeply, wrong top-level shape) with `INVALID_INPUT` and no traceback.
- Fails closed on: a file over 20 MiB; total at/over 90% of 200 MiB
  (`APPROACHING_TOTAL_LIMIT`) or over 200 MiB (`TOTAL_OVER_LIMIT`);
  duplicate names after NFC + strip + casefold; malformed entries
  (empty/path-like/control-char/overlong name, bool/non-integer/negative
  bytes). More than 200 files is never a violation by itself.
- Limits are MiB (1024-based), matching the studio knowledge limits
  (200 MB total, 20 MB per file) as previously applied in I-181.

Tests: `python3 -m unittest discover -s tests`
Examples: `examples/clean.json` (exit 0), `examples/broken.json` (exit 1).

NOT TESTED: live Pachat Knowledge listing as guard input, decimal-MB
interpretation, Muse 15 review, Leader acceptance/I-00, merge/CI.
No self-closure, no overall PASS claim.
