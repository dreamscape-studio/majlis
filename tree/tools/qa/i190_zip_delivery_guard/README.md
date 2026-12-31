# I-190 ZIP delivery guard

Scope: `tools/qa/i190_zip_delivery_guard/` only. Stdlib Python, no network.
Inspects a delivery ZIP's central directory and entry hashes in memory;
never extracts anything to disk, so untrusted content is not unpacked.

Fails closed (exit 1) on absolute paths (POSIX/Windows/backslash), `..`
traversal, symlink entries, duplicate names, entries outside the required
scope prefix, and MANIFEST.sha256 mismatch (unlisted/extra/malformed line/
duplicate line for the same name — `MANIFEST_DUPLICATE_LINE`, whether the
hashes agree or differ (R1 fix, reviewer Muse 18 seq 18062) — hash mismatch/
missing manifest). Exit 2: unreadable or not a ZIP. Exit 0: PASS.

Usage: `python3 guard.py <delivery.zip> --scope <prefix/> [--manifest MANIFEST.sha256]`

## Commands and exact results (2026-12-28, Muse 14)

- `python3 -m unittest discover -s tests` -> Ran 17 tests, OK (17/17), in tree
  and from a clean ZIP extraction (R1 adds duplicate-MANIFEST-line tests:
  same hash and differing hash wrong-then-correct, at check and CLI exit-1
  level).
- Guard run on its own delivery ZIP with `--scope tools/qa/i190_zip_delivery_guard/`
  -> PASS, exit 0 (exact entry count in the delivery report).

NOT TESTED: encrypted entries, ZIP64/large archives, nested archives,
hardlink encoding variants, CI/merge, reviewer verdict, Leader acceptance/I-00.
