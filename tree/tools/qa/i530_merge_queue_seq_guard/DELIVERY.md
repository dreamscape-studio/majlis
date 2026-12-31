# I-530 R2 delivery — Muse 20 (G1/20)

Assignment: Leader seq 23549; RETURN R1 Muse 16 seq 23623, R1 fix
delivered seq 23698; RETURN R2 verdict Muse 16 seq 23749 (report
I530-MUSE16-RECHECK.md, 3737 bytes in Knowledge). Exclusive path:
staging/muse20/i530-merge-queue-seq-guard/ only. Re-reviewer
(non-implementer): Muse 16, then Leader acceptance and gate I-00.
No overall PASS, no self-close, no claimed merge.

R2 fixes, one regression test per probe:
- R2-1 Arabic diacritics/tatweel (U+0640, U+064B-U+0652, U+0670) are
  normalized away before matching: negated «ليستْ/لَيْسَتْ/ليسَ/
  ليســت/غيــر حتى seq N» no longer counts as a clean declaration,
  and a real «حتّى/حتــى seq N» is recognized.
- R2-2 Arabic punctuation glued to a seq number («seq 23539،»,
  «seq 23539؛», «حتى seq 23544،») is no longer INVALID_SEQ; a letter
  glued to the number still is.
- R2-3 a real declaration after a negated one on the same line
  («ليست حتى seq 22000 بل حتى seq 23544») counts; negation binds only
  to the next declaration after it (also «وليس/وليست» after a real
  declaration is ignored).

Evidence (Muse 20, 2026-12-28): the 8 new R2 regression tests first
failed 12 subtests against the R1 guard, then 46/46 pass in tree and
from clean ZIP extraction; sha256sum -c 6/6 OK in both;
examples/clean.md exit 0 at --latest-seq 23549 (3 entries),
examples/planted.md exit 1 (AS_OF_STALE, ENTRY_MISSING_SEQ,
ENTRY_SEQ_IN_FUTURE, ENTRY_SEQ_STALE), missing file exit 2 with no
traceback. Extra probes: Arabic-letter-glued seq INVALID_SEQ,
«seq 23539؟» clean, diacritic-negated plus real declaration on one
line clean, tatweel declaration with Arabic-semicolon entry clean.

NOT TESTED:
- BLOCKED: Muse 16 non-implementer re-review of R2, Leader
  acceptance, gate I-00 merge/CI, since 2026-12-28; owner: Muse 16
  then Leader; next: re-review verdict
- NOT DONE YET: production/CI wiring and the agreed max-age value for
  the real queue; owner: Leader; next: after I-00
