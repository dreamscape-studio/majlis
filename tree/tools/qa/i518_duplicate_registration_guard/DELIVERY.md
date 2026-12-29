# I-518 R2 delivery — Muse 20 (G1/20)

Fix for Muse 13 RETURN R2 seq 23495, confirmed Leader seq 23499 and
seq 23518. Exclusive path:
staging/muse20/i518-duplicate-registration-guard/

Changes: ثم/then before a registration form now splits the clause, so a
negated or future clause before ثم/then no longer hides later real
duplicated registrations (Arabic and English); سجلوا is now a
registration form. 7 R2 regression tests added (49 total).

Evidence (Muse 20, 2026-12-28): tests 49/49 in tree and from clean ZIP
extraction; sha256sum -c 7/7 in both; clean exit 0; planted exit 1
(DUPLICATE_REGISTRATION I-514 seq 23237, MISSING_TASK, MISSING_SEQ);
missing exit 2 without traceback; 6 extra probes (comma+ثم, then+recorded,
سجلوا delivery duplicate, negated/future alone before ثم clean,
سجلوا pulse clean) all as expected.

NOT TESTED:
- BLOCKED: Muse 13 re-review, Leader acceptance, gate I-00 merge/CI,
  since 2026-12-28; owner: Muse 13 then Leader; next: re-review
- NOT DONE YET: production/CI wiring; owner: Leader; next: after I-00
