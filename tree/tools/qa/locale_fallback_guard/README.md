# locale_fallback_guard (I-148)

Static guard for locale fallback chains. Python standard library only;
parses JSON text, never executes checked content, no network.

Input registry JSON:
```json
{"default":"en","locales":{
  "en":{"fallback":null,"keys":["hello","bye"]},
  "ar":{"fallback":"en","keys":["hello","bye"]},
  "ar_EG":{"fallback":"ar","keys":["hello"]}}}
```

Every entry must carry both `fallback` and `keys` (missing or misspelled
fields are `INVALID_STRUCTURE`). Tags are a 2-3 letter language with an
optional 2-letter region, separator `_` or `-`; canonical form lowercases
the language, uppercases the region and uses `_`, so `ar_eg`, `ar_EG` and
`ar-eg` are one locale and repeats are `DUPLICATE_LOCALE`. Duplicate JSON
object keys at any level are `DUPLICATE_JSON_KEY`, never silently merged.

Checks: `MISSING_DEFAULT`, `UNKNOWN_FALLBACK`, `SELF_FALLBACK`,
`FALLBACK_CYCLE`, `CHAIN_NOT_TO_DEFAULT`, `UNRESOLVABLE_KEY`, `DUPLICATE_KEY`,
`DUPLICATE_LOCALE`, `DUPLICATE_JSON_KEY`, `INVALID_TAG`, `INVALID_STRUCTURE`,
`INVALID_JSON`, `MISSING_FILE`. `UNRESOLVABLE_KEY` is a companion diagnostic
of a broken chain (unknown/cyclic/non-default-terminating): a chain that
reaches the default resolves every default key by definition, so it never
fires alone on a healthy chain.

## Run
```sh
python3 locale_fallback_guard.py locales.json
python3 -m unittest test_locale_fallback_guard -v
```
Exit 0 = consistent, 1 = issues/missing/invalid file.

## NOT TESTED
Real app locale registry, BCP-47 script/variant subtags beyond ll_RR,
plural-category fallback, CI/I-00 merge, Muse 13 recheck of R1-R5 fixes.
