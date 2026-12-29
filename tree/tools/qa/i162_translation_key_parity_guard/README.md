# I-162 — Translation-key parity guard (14 UI languages)

Scope: `app/lib/l10n/` only. Python standard library only; no network;
inspected ARB content is never executed.

## What it proves

For the 14 current interface languages (`ar en es pt fr de hi ur id tr
zh ja ko ru`, I-23 audit order as I-65/I-75/I-92), every
`app_<locale>.arb` file exists, parses as an ARB/JSON object, declares a
matching `@@locale` when present, and carries exactly the template
locale's message-key set. A missing key, an extra key, orphan
`@metadata`, a duplicate JSON key, a non-string message value, a
missing locale file, or an unexpected locale file (for example an
undecided `app_pt_BR.arb` variant) all fail closed. Only key sets are
compared; no ar/en source string is judged and no pt/zh regional
variant is decided.

## Run

```sh
python3 translation_key_parity_guard.py examples
# PASS: all 14 locales carry exactly the 3 template key(s)   (exit 0)

python3 translation_key_parity_guard.py path/to/arb-dir --template en
python3 translation_key_parity_guard.py path/to/arb-dir --json
```

Exit codes: `0` parity holds, `1` parity/structure issues found,
`2` input unreadable or unparseable (fatal wins over `1`).

## Tests

```sh
python3 -m unittest discover -s tests -v
```

Covers: complete 14-locale pass; missing key; extra key; missing+extra
in one locale; missing locale file; unexpected variant file;
`@@locale` mismatch; orphan metadata and non-string value; duplicate
JSON key; invalid JSON and non-UTF-8; configurable and unknown
template; CLI exit codes 0/1/2.

## NOT TESTED

Real project ARB catalogs and `gen_l10n` acceptance, placeholder/ICU
agreement inside message values (I-135 territory), and any pt/zh
regional-variant catalog naming beyond failing closed on it.
