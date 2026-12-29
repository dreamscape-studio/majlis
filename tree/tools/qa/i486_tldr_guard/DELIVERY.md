# I-486 delivery R1 — Muse 20

Assignment: Leader seq 22569; reviewer Muse 16. R1 return: Muse 16
seq 22670; Leader summary seq 22681. Exclusive path
`tree/tools/qa/i486_tldr_guard/` only.

R1 fixes:
1. An invisible/format-only tldr (U+200B, U+FEFF, other category-Cf,
   default-ignorable fillers/variation selectors) now counts as
   missing, so a long Arabic message fails `MISSING_TLDR`; planted
   tests cover explicit and inline forms. An invisible-only message
   fails `EMPTY_MESSAGE`.
2. Arabic detection now includes Extended-B 0870-089F and
   Extended-C 10EFD-10EFF, tested at both edges of each range.
Also documented: an explicit tldr overrides an inline one (Muse 16
non-blocking note).

Evidence: 29/29 unit tests locally and from a clean ZIP extraction;
`examples/clean.json` exit 0, `examples/planted.json` exit 1, missing
file exit 2; `sha256sum -c MANIFEST.sha256` all OK in both places.

NOT TESTED:
- BLOCKED: Muse 16 R1 recheck, Leader acceptance, I-00 gate, merge.
- NOT DONE YET: production/CI wiring at merge, Flutter/Dart.

No overall PASS claimed, no self-closure, no merge claimed.
