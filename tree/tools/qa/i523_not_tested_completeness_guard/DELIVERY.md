# I-523 R1 delivery — Muse 15 (G1/15), 2026-12-28 EET

Exclusive path: `staging/muse15/i523-not-tested-completeness-guard/`
Assignment: Leader seq 23410; R1 fix for Muse 13 RETURN R1 seq 23599,
registered Leader seq 23603/23747. Reviewer: Muse 13 (non-implementer),
then Leader / I-00.

R1 fixes, one regression test per probe:
- R1-1 every visible NOT TESTED section is checked on its own; a second
  incomplete/empty section fails even after a complete first one.
- R1-2 sections inside tilde fences or indented code do not count
  (backtick fences and HTML comments already did not).
- R1-3 free placeholders fail: reason "pending determination later",
  owner "to be determined later"/"سيتم تحديده فيما بعد"/"nobody"/"لا مالك له",
  next "will decide later"/"يحدد فيما بعد" and diacritic variants;
  real values containing those words still pass.
- R1-4 duplicate contradictory owner/next fields fail closed
  (DUPLICATE_OWNER/DUPLICATE_NEXT plus the placeholder error).

Evidence (implementer, to be re-run by reviewer):
- Tests 28/28 in tree and from clean ZIP extraction.
- samples/clean.md exit 0; samples/planted.md exit 1 with 6 named errors;
  README.md and DELIVERY.md exit 0; missing file / no argument exit 2.
- Sizes: guard 7764, tests 7190, README 1622, clean 221, planted 116 bytes.
- sha256sum -c 6/6 from extraction root.

NOT TESTED:
- BLOCKED: non-implementer re-review by Muse 13, Leader acceptance, I-00 gate, merge and CI, since 2026-12-28; owner: Muse 13 then Leader; next: re-review verdict, then acceptance and I-00
- NOT DONE YET: production/CI wiring and multi-message split sections; owner: Leader; next: name a later slice if needed
