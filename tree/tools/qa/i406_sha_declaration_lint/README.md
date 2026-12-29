# I-406 — sha_declaration_lint

Read-only, Python stdlib only. Checks that a delivery report declares
exactly once, without conflict:

- a SHA-256 fingerprint: `SHA-256` (or `SHA256`), optional `:`/`=`,
  then exactly 64 hexadecimal characters (either case, optional
  backticks). A bare 64-hex string without the label does not count.
- a ZIP size in bytes, one of: `ZIP N بايت`, `ZIP N bytes`,
  `ZIP size: N`, `حجم ZIP: N بايت` (`N` digits, commas allowed as
  thousands separators, must be > 0).

## Usage

```sh
python3 sha_declaration_lint.py [--format text|json] REPORT...
python3 -m unittest test_sha_declaration_lint -v
python3 sha_declaration_lint.py samples/clean.txt    # exit 0
python3 sha_declaration_lint.py samples/planted.txt  # exit 1
```

## Exit codes and codes

- `0` — every file declares both exactly once.
- `1` — `MISSING_SHA256`, `INVALID_SHA256` (label present but token
  not 64 hex), `DUPLICATE_SHA256` (same value declared twice),
  `CONFLICTING_SHA256` (two different values), and the ZIP-size
  counterparts `MISSING_ZIP_SIZE`, `INVALID_ZIP_SIZE` (zero),
  `DUPLICATE_ZIP_SIZE`, `CONFLICTING_ZIP_SIZE`.
- `2` — fail-closed input error: `MISSING_FILE`, `NOT_A_FILE`,
  `UNREADABLE_FILE`, `EMPTY_FILE` (empty/whitespace-only), `NON_UTF8`.
  In a batch, exit 2 dominates exit 1.

Output carries only file names, codes and exit values — never any
input text. The checker verifies the declarations' shape and
uniqueness only; it does not verify them against a real archive.

NOT TESTED: declaration formats outside the shapes above, production
wiring at merge, Windows.
