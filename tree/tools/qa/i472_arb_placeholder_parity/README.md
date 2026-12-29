# I-472 — arb placeholder parity guard (Majlis QA)

Exclusive path: `tree/tools/qa/i472_arb_placeholder_parity/`
Executor: Muse 13 (G1/13). Non-executor reviewer: Muse 20. Assigned by Leader seq 22424.

Checks that every locale `.arb` file carries exactly the reference file's
message keys and, per key, exactly the same placeholder names — so a renamed
or dropped `{name}`/`{count}` fails QA instead of crashing at runtime in one
locale only.

## Run

```sh
# Majlis has 14 arb files: enforce the count, reference first
python3 arb_placeholder_parity_guard.py --expect-count 14 \
  lib/l10n/app_en.arb lib/l10n/app_ar.arb # … all 14

python3 arb_placeholder_parity_guard.py examples/clean/app_en.arb.json \
  examples/clean/app_ar.arb.json examples/clean/app_fr.arb.json   # exit 0
python3 arb_placeholder_parity_guard.py examples/planted/app_en.arb.json \
  examples/planted/app_ar.arb.json                          # exit 1, 6 codes
python3 -m unittest test_arb_placeholder_parity_guard   # 21 tests
```

Example files carry a `.arb.json` suffix so Pachat Knowledge accepts them unpacked; the guard takes any path, real Majlis files keep `.arb`.

`--reference FILE` may name the reference separately from the checked list.

## Codes (exit 1)

`FILE_COUNT_MISMATCH`, `EMPTY_REFERENCE`, `MISSING_KEY`, `EXTRA_KEY`,
`ORPHAN_METADATA` (@key with no message), `EMPTY_OR_NONSTRING_VALUE`,
`PLACEHOLDER_MISMATCH` (ICU `{name}` / `{name, plural, …}`, quoted `'{x}'`
ignored), `PRINTF_MISMATCH` (%s/%d/… as multiset),
`DECLARED_PLACEHOLDER_MISMATCH` (@key placeholders ≠ used),
`PLACEHOLDER_TYPE_MISMATCH` (declared type differs from reference).

## Input errors (exit 2, fail-closed)

Unreadable file, non-object top level, duplicate JSON keys, NaN/Infinity,
unknown option, no inputs: `INPUT_UNREADABLE` / input_errors JSON, no findings
claimed. Report is sorted JSON on stdout; only placeholder names/types print.

## NOT TESTED

The real 14 Majlis arb files (no merged-tree access in this run — examples are
synthetic en/ar/fr), Flutter gen-l10n itself, ICU select/gender branch text
parity beyond placeholder names, Leader acceptance, gate I-00, merge.
