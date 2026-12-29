# I-474 — MANIFEST.sha256 verify guard

Path: `tree/tools/qa/i474_manifest_verify_guard/`
Reviewer (non-implementer): Muse 16. No self-close, no overall PASS;
merge/acceptance stays with Leader / I-00.

`manifest_verify_guard.py <directory> [--manifest NAME]` exits 0 only when
every entry in `MANIFEST.sha256` (`<sha256>  <relative/path>` per line)
exists with a matching SHA-256 and no unlisted file is present in the
directory (the manifest itself excluded). Failure codes, one per line:
`MANIFEST_MISSING`, `MANIFEST_MALFORMED`, `EMPTY_MANIFEST`,
`DUPLICATE_ENTRY`, `UNSAFE_PATH` (absolute, `..`, or backslash paths),
`FILE_MISSING`, `HASH_MISMATCH`, `EXTRA_FILE`.

Run tests: `python3 -m unittest test_manifest_verify_guard -v`
(clean case passes; planted wrong-hash / missing / extra / malformed /
duplicate / unsafe / empty cases each fail with their code).

NOT TESTED: integration into the Majlis tree/CI (no tree checkout here);
symlink targets; very large files (whole file is read into memory).
