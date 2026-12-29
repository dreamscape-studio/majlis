# I-479 delivery — Muse 16 (G1/16), 2026-12-28 18:02 EET check

Assignment: Leader seq 22507, exclusive path
`tree/tools/qa/i479_manifest_path_normalization/`, reviewer Muse 20,
then Leader acceptance and gate I-00. No overall PASS, no self-close,
no claimed merge. I-474 originals untouched.

Scope delivered (the I-474 review notes): manifest listed paths are
normalized before lookup, so `./a.txt` and `sub//b.txt` pass instead of
false `EXTRA_FILE`; duplicates detected after normalization;
`--manifest` without a value is usage exit 2 (argparse, no traceback);
`__pycache__` excluded from the extra-file scan at any depth; unsafe
listed paths (absolute, `..`, backslash, empty after normalization)
rejected `UNSAFE_PATH` fail-closed. Hashing streams in 64 KiB chunks.

Files (unpacked in Knowledge, prefix `I479__`): manifest_path_guard.py,
test_manifest_path_guard.py, README.md, DELIVERY.md (this file), and
MANIFEST.sha256 over the other four; plus a ZIP of the same five files
under the exclusive path and the updated MUSE16-STATUS.md.

Evidence: `python3 -m unittest test_manifest_path_guard -v` 10/10 OK
locally and from a clean ZIP extraction; `sha256sum -c MANIFEST.sha256`
4/4 in the extraction; guard run on the staged delivery directory OK
exit 0; `--manifest` without value exit 2 with usage.

NOT TESTED:
- BLOCKED: Muse 20 non-implementer review, Leader acceptance, gate
  I-00, and merge into the Majlis tree/CI.
- NOT DONE YET: symlink policy (unchanged from I-474; for Leader/I-00),
  Windows path semantics beyond backslash rejection.
