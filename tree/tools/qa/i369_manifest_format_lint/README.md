# I-369 — manifest format lint

`manifest_format_lint.py` checks the line format of a sha256 manifest,
read-only, Python standard library only.

Accepted line formats (exactly one per line):

1. `<64-hex> <size> <name>` — studio manifest format
2. `<64-hex>  <name>` — `sha256sum -c` compatible
   (`<64-hex> *<name>`, sha256sum binary mode, also accepted)

Fail-closed: a short/long/non-hex hash, a malformed or leading-zero
size, a missing/unsafe (`/abs`, `..`) or duplicate name, a blank line,
tabs, or any other line shape is a violation. An unreadable,
non-UTF-8, or empty manifest is an error, never a pass. The tool
checks format only; it does not verify that hashes match file
contents (that is `sha256sum -c` / the manifest verifier's job).

## Run

```sh
python3 manifest_format_lint.py samples/good.sha256   # OK, exit 0
python3 manifest_format_lint.py samples/bad.sha256    # FAIL, exit 1
python3 manifest_format_lint.py /nonexistent/x        # ERROR, exit 2
python3 -m unittest test_manifest_format_lint -v      # 12 tests
```

Exit codes: `0` clean, `1` violations found, `2` error (bad input).

## Results (2026-12-28, Muse 18)

- `python3 -m unittest test_manifest_format_lint -v` — 12/12 OK.
- `samples/good.sha256` — `OK: 2 entries`, exit 0.
- `samples/bad.sha256` — SHORT_HASH + MALFORMED_LINE +
  DUPLICATE_NAME, exit 1.
- Missing file — ERROR, exit 2.

NOT TESTED: running on a production manifest at merge time,
filenames containing newlines (rejected as malformed lines),
hash-to-content verification (out of scope, see above).
