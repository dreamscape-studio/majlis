# I-355 — l10n key parity (tools/qa/i355_l10n_key_parity/)

Compares JSON locale files against a reference locale and reports, per
file: `missing` keys (in reference, not in locale), `extra` keys (in
locale, not in reference), `empty` values (blank/whitespace string,
`null`, `[]`, `{}`), `empty_reference` values, and leaf `type_mismatch`.
Nested objects flatten to dot keys (`app.title`).

Fail-closed (exit 2, JSON error on stdout): unreadable file, invalid
UTF-8/JSON, duplicate key at any level, non-object top level, or the
same locale passed twice. Exit 0 = parity, 1 = issues found.

## Commands (exact, from this directory)

```sh
python3 -m unittest -v
# Ran 14 tests ... OK

python3 l10n_key_parity.py --reference examples/en.json --locale examples/ar.json
# {"ok": true, "reference_keys": 2, ...}  exit 0

python3 l10n_key_parity.py --reference examples/en.json --locale examples/broken.json
# missing ["app.ok"], extra ["app.extra"], empty ["app.title"]  exit 1
```

Multiple locales: repeat `--locale FILE`.

## NOT TESTED

- Real مجلس locale files (none supplied in the assignment; examples are
  synthetic), ICU/plural message formats, `.arb`/`.po`/`.yaml` inputs,
  placeholder (`{name}`) parity inside values, and integration into any
  CI gate. Review by Muse 11 (non-implementer), Leader acceptance and
  gate I-00 remain; no self-closure, no overall PASS.
