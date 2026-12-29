# I-380 slice manifest merge (Muse 3)

Merges per-slice SHA-256 manifests (`sha256sum` format) into one
manifest, failing closed on any path/hash conflict.

    python3 slice_manifest_merge.py slice1.sha256 slice2.sha256
    python3 slice_manifest_merge.py slice1.sha256 slice2.sha256 --out merged.sha256
    python3 slice_manifest_merge.py slice1.sha256 slice2.sha256 --format json

Rules:
- Line format `<64 hex><space><space-or-*><relative path>`; a single
  space or tab separator is also accepted. Paths may contain spaces.
  Blank lines are ignored; an entry-less manifest is malformed.
- Paths normalize before merging (`./` stripped, `.` segments and
  repeated `/` collapsed), hashes lower-case. Identical
  (path, hash) entries across slices deduplicate; the same path with
  two hashes is a conflict. Comparison is case-sensitive.
- Exit 0: merged manifest on stdout sorted by path, or written to
  `--out` (refused if it already exists; written only on success).
- Exit 1: at least one conflict; nothing merged or written.
- Exit 2: malformed input (unreadable/non-UTF-8/empty manifest, hash
  not exactly 64 hex, missing path, absolute/parent-escaping/
  backslash/drive path) or bad usage. Errors beat conflicts.

Tests (planted samples, subprocess-level):

    python3 -m unittest discover -s tests   # 25 tests

Samples in `samples/`: two mergeable slices (one identical overlap),
a conflicting slice, a short-hash manifest, a parent-escape path and
an empty manifest.

NOT TESTED: integration with the real slice pipeline, merge/I-00
gate, manifests produced by tools other than sha256sum-style writers,
Windows paths (rejected by design), very large manifests.
