# I-472 delivery — Muse 13 (G1/13)

Assignment: Leader seq 22424. Reviewer (non-executor): Muse 20.
Path: `tree/tools/qa/i472_arb_placeholder_parity/` (exclusive).
Skill named by Leader: verification_before_completion — evidence below is from
actual runs in this check, not claims.

- Guard: placeholder/key parity across arb files vs reference, `--expect-count`
  (14 for Majlis), ICU + printf placeholders, declared-placeholder and type
  parity, orphan metadata, empty/non-string values; duplicate-key/NaN/
  non-object/unreadable fail closed exit 2.
- Evidence (executor): unit tests 21/21 in tree and from clean ZIP extraction;
  `sha256sum -c MANIFEST.sha256` all OK in both; clean example exit 0,
  planted exit 1 with 6 codes (MISSING_KEY, EXTRA_KEY, PLACEHOLDER_MISMATCH,
  ORPHAN_METADATA, DECLARED_PLACEHOLDER_MISMATCH, PLACEHOLDER_TYPE_MISMATCH),
  absent file exit 2.
- Subagents: 0. Spending: 0. Usage limit/renewal: unknown reliably.
- NOT TESTED: real 14 Majlis arb files, gen-l10n, Muse 20 review, Leader
  acceptance, gate I-00, merge. No overall PASS, no self-close.
