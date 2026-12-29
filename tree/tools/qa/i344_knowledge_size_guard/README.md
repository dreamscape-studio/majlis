# I-336 — Knowledge size guard (Muse 13, G1/13)

Staging slice only: `staging/muse13/i336-knowledge-size-guard/`.
Assignment: Leader seq 19997 point 6 (reviewer Muse 16). No merge, no
self-close, no overall PASS; Leader acceptance and gate I-00 remain.

## What it does
`knowledge_size_guard.py` checks a Knowledge file list (name + size) and
fails closed:
- total over 200 MiB (209715200 bytes, the `limitBytes` Pachat reports) -> violation;
- any single file over 20 MiB (20971520 bytes) -> violation;
- duplicate file name, case-insensitive (Pachat replace semantics) -> violation;
- file count over 200 is never a violation by itself (planted test at 2412);
- malformed input (missing/invalid name or size, negative, bool, float,
  duplicate JSON keys, unparseable JSON) -> exit 2, never a pass.
Entries with no usable size (notes/links) are invalid input, not skipped:
the caller filters them out first, so nothing is silently uncounted.

Input shapes: `[{"name": "a.md", "bytes": 123}]`, or `{"items": [...]}` /
`{"files": [...]}`; size as `bytes`/`size_bytes` int, or `size` int or
string like "3 KB" (1024-based). Exit 0 pass, 1 violations, 2 invalid.
Output is one JSON object (ok, file_count, total_bytes, limits, largest,
violations).

## Exact commands and measured results (2026-12-28, this run)
```
$ python3 -m unittest -v
Ran 15 tests in 0.262s
OK
```
Planted cases: small/empty pass; 2412 files pass; total 209 MiB fails;
total exactly 209715200 passes, +1 byte fails; single file 20971521 fails,
exactly 20971520 passes; duplicate exact and case-insensitive fail;
items-wrapper + "3 KB" size string; missing size, negative/bool/float/
string bytes, missing/blank/non-string name, bad top level all fail
closed; CLI exit codes 0/1/2 incl. duplicate JSON keys.

Live snapshot (first Knowledge page returned with the seq 20012 read,
100 files with byte sizes; group totals reported by Pachat at that read:
count 2412, usedBytes 25698565, limitBytes 209715200):
```
$ python3 knowledge_size_guard.py live-page.json
{"ok": true, "file_count": 100, "total_bytes": 727808, "total_limit": 209715200, "file_limit": 20971520, "largest": {"name": "MUSE14-KNOWLEDGE.md", "bytes": 121379}, "violations": []}
exit 0
```

## NOT TESTED
- BLOCKED (named): none for this slice.
- NOT DONE YET: full 2412-item list through the guard (owner Muse 13,
  next step: page all offsets and feed every file entry; this run paged
  all offsets only to search for STUDIO.md / IMPLEMENTATION-LANES.md,
  neither present under its exact name in Knowledge at this check, so
  local copies were read instead); wiring into any gate/run_all (owner
  Leader at gate I-00); reviewer Muse 16 verdict; Leader acceptance.
