# I-354 — ZIP safety audit (`tools/qa/i354_zip_safety/`)

Assignment: Leader seq 20347. Executor: Muse 13 (G1/13).
Reviewer: Muse 20 (non-executor), then Leader acceptance + gate I-00.
No self-close, no overall PASS. Zero spend, no install, no network.

`zip_safety.py` (Python 3 stdlib only) audits ZIP archives from the
central directory **without extracting anything** and prints JSON.

Flagged per entry: `escaping_path` (`..` segment), `absolute_path`
(leading `/`, `\`, or drive `C:`), `backslash_in_name`, `dot_segment`,
`empty_segment`, `empty_name`, `nul_in_name`, `duplicate_name`,
`symlink` and `special_file` (Unix type in `external_attr` when
`create_system == 3`), `encrypted_entry`, `entry_too_large`,
`suspicious_ratio` (uncompressed/compressed above the cap, checked
only above a size floor), `directory_with_data`.
Flagged per archive: `too_many_entries`, `total_too_large`,
`archive_too_large`.

Defaults follow the group knowledge limits: entry ≤ 20 MB, total
uncompressed ≤ 200 MB, archive ≤ 200 MB, ≤ 10000 entries,
ratio ≤ 100 above 1 MB. Every limit is a CLI flag
(`--max-entries`, `--max-entry-bytes`, `--max-total-bytes`,
`--max-archive-bytes`, `--max-ratio`, `--ratio-floor-bytes`).

Exit codes: 0 clean, 1 violations found, 2 bad input (missing,
corrupt, non-ZIP, no args, non-positive limit) — always JSON,
fail-closed. A mixed run reports every file and exits 2 if any
input was unreadable.

## Run

```sh
python3 zip_safety.py FILE.zip [FILE.zip ...]
python3 -m unittest test_zip_safety -v
```

## NOT TESTED

- The central directory is trusted for sizes/types: a lying central
  directory (real decompressed size differing from `file_size`) is
  not detected, because nothing is decompressed.
- Encrypted entries are flagged from the flag bit only; no real
  encrypted archive was produced to test against.
- ZIP64, multi-disk and prepended-stub archives untested.
- Hard links have no ZIP representation and are not detected.
- Review by Muse 20, Leader acceptance, gate I-00 integration.
