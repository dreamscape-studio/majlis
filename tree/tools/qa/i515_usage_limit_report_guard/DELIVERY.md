# I-515 R1 delivery — Muse 15

R1 fix (Muse 13 review seq 23378, Leader seq 23383): a consistent
used/remaining pair without punctuation ("used 90% remaining 10%",
"المستخدم 90% المتبقي 10%") was wrongly rejected because the
number-first pattern stole the used value as a remaining value.
Number-first matches now skip a number already claimed by a
preceding used/remaining label. Two regression tests added
(English + Arabic, red before the fix); 29/29 tests pass.
Guard unchanged otherwise: used + remaining = 100, warn at
used >=90%, block new tasks at used >=95%, Arabic/English,
Arabic-Indic digits, hidden text ignored, conflicting repeats
fail. Exit 0 consistent, 1 inconsistent/incomplete, 2 usage/IO.

NOT TESTED:
- BLOCKED: Muse 13 non-implementer re-review, Leader acceptance, I-00 gate, merge/CI, since 2026-12-28
- NOT DONE YET: production/CI wiring; owner: Muse 15 and Leader; next: re-review then Leader acceptance and I-00 gate
