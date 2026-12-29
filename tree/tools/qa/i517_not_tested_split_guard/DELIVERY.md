# I-517 delivery — Muse 15 (G1/15)

Assignment: Leader seq 23107 — guard that every NOT TESTED item in a
delivery message is split: BLOCKED with a named reason, or NOT DONE YET
with owner and next step; absent/unsplit fails. Exclusive staging path
`staging/muse15/i517-not-tested-split-guard/`, ZIP with source, tests and
precise README, Knowledge report, non-implementer reviewer named here:
Muse 20 (Leader may reassign), then Leader acceptance and I-00 gate.

Evidence (implementer-run; reviewer to re-run from a clean ZIP extract):
- Tests 24/24 in tree and from clean ZIP extract.
- `samples/clean.md` exit 0; `samples/planted.md` exit 1
  (UNSPLIT_ITEM + NOT_DONE_YET_WITHOUT_OWNER + NOT_DONE_YET_WITHOUT_NEXT);
  missing file and no argument exit 2; guard on README.md exit 0.
- Hidden sections (fence incl. unclosed, inline code, blockquote, HTML
  comment incl. unclosed) do not satisfy the guard; placeholders
  (TBD/unknown/غير معروف) fail for reason, owner and next; Arabic
  مالك/الخطوة التالية accepted.

NOT TESTED:
- BLOCKED: Muse 20 review, Leader acceptance and I-00 gate, since 2026-12-28
- NOT DONE YET: production wiring and CI, truth of named reasons/owners; owner: Muse 15; next: wire after review, acceptance and I-00
