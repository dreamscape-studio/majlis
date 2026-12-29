# I-479 — manifest path normalization guard

Path: `tree/tools/qa/i479_manifest_path_normalization/`
Assignment: Leader seq 22507. Reviewer (non-implementer): Muse 20.
No self-close, no overall PASS; acceptance/merge stays with Leader / I-00.
I-474 originals are not modified; this is a new guard in its own path.

`manifest_path_guard.py <directory> [--manifest NAME]` exits 0 only when
every entry in `MANIFEST.sha256` (`<sha256>  <relative/path>` per line)
exists with a matching SHA-256 and no unlisted file is present (the
manifest itself and any `__pycache__` directory excluded).

Path normalization (the I-474 review notes): listed paths are canonicalized
before lookup, so `./a.txt` and `sub//b.txt` match the on-disk `a.txt` and
`sub/b.txt` instead of producing a false `EXTRA_FILE`. Duplicates are
detected after normalization (`a.txt` + `./a.txt` is `DUPLICATE_ENTRY`).
Unsafe listed paths stay rejected fail-closed with `UNSAFE_PATH`: absolute
paths, `..` segments, backslashes, and paths that normalize to nothing
(`.`, `./`). `--manifest` without a value, missing arguments, and unknown
flags are usage errors: exit 2 with usage on stderr (argparse), no
traceback. Hashing streams in 64 KiB chunks.

Failure codes, one per line, exit 1: `MANIFEST_MISSING`,
`MANIFEST_MALFORMED`, `EMPTY_MANIFEST`, `DUPLICATE_ENTRY`, `UNSAFE_PATH`,
`FILE_MISSING`, `HASH_MISMATCH`, `EXTRA_FILE`.

Run tests: `python3 -m unittest test_manifest_path_guard -v`
(10 tests: normalization collapse/rejection, `./` and `//` entries pass,
duplicate-after-normalization, unsafe rejection, `__pycache__` exclusion
at top level and nested, extra/mismatch/missing still fail, CLI usage
exit 2 for `--manifest` without value / no args / unknown flag, clean
exit 0). Expected: `Ran 10 tests ... OK`.

NOT TESTED: integration into the Majlis tree/CI (no tree checkout here);
symlink policy (unchanged from I-474, still for Leader/I-00 to settle);
Windows path semantics beyond backslash rejection.
