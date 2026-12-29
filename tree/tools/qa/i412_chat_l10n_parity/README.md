# I-412 — chat l10n parity guard (`tools/qa/i412_chat_l10n_parity/`)

Stdlib-only, no network. Verifies chat-string parity across exactly 14 ARB files:
every ARB carries exactly the declared chat keys (none missing, no extra
chat-prefixed key), values are non-empty strings, locales are 14 distinct,
`@@locale` matches the filename suffix when both exist, and duplicate JSON keys
fail closed. Non-chat keys are out of scope. The 14 locale names are not invented
here: pass `--expected-locales a,b,...` (exactly 14) to match a declared list.

## Usage
    python3 chat_l10n_parity.py <arb_dir> --declared-keys samples/declared_chat_keys.txt [--expected-locales ar,en,...] [--json]

Exit codes: 0 parity holds, 1 violations (each named by locale/key), 2 usage/IO.

## Evidence in this delivery
- `python3 -m unittest test_chat_l10n_parity -v`: generated 14-ARB fixture with the
  declared keys in `samples/declared_chat_keys.txt` passes (exit 0); a planted
  missing `chatSend` in `ar` is rejected (exit 1, MISSING_CHAT_KEY named), as are
  extra chat keys, 13 locales, empty values, duplicate declared/JSON keys, and
  expected-locale mismatches. Fixture locales are test data, not the app list.

## NOT TESTED
- BLOCKED: the real مجلس ARB files and the actual 14-locale list were not in the
  newest Knowledge items read this run, so parity on production strings is unproven.
- NOT DONE YET: flutter gen-l10n acceptance, placeholder/ICU shape, translation
  quality beyond non-empty, nested ARB directories (non-recursive by design),
  Windows, device layers, Leader acceptance / I-00 gate / merge.
