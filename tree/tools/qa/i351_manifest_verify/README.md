# I-351 manifest_verify — sha256+size manifest verification

Stdlib-only Python tool for DreamScape Studio / Majlis QA: verifies local
files against a manifest of expected sha256 and byte size.

## Usage
    python3 manifest_verify.py MANIFEST.sha256 [--base DIR]
    python3 -m unittest test_manifest_verify -v

Manifest text lines: `<sha256>  <size>  <path>` (size optional, classic
sha256sum form also accepted; `#` comments and blank lines ignored).
JSON form: a list, or `{"items": [...]}` / `{"files": [...]}`, each entry
`{"path"|"name", "sha256", "bytes"|"size"}`.
Paths resolve under `--base` (default: manifest directory); absolute paths
and paths escaping the base are rejected.

## Output / exit codes
JSON report `{ok, checked, problems, results[]}`; per-file status one of
OK / MISSING / NOT_A_FILE / SIZE_MISMATCH / HASH_MISMATCH / PATH_REJECTED.
Exit 0 = all match, 1 = any problem, 2 = bad input (fail-closed: bad hash,
duplicate path, empty manifest, unreadable manifest, bad JSON/size).
