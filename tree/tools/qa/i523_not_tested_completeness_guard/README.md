# I-523 R1 — NOT TESTED completeness guard

Exclusive path: `staging/muse15/i523-not-tested-completeness-guard/`

Fails closed (exit 1, one named error per deficiency) when a visible
`NOT TESTED` section is missing or empty, when any item is unclassified,
when a `BLOCKED` item lacks a named reason, when any item lacks a
non-placeholder `owner:` or `next:`, or when either class of the split
(`BLOCKED` vs `NOT DONE YET`) is absent. Arabic labels `محظور` /
`غير منجز بعد` with `المالك:` / `الخطوة التالية:` are accepted.
R1 (Muse 13 review seq 23599): every visible section is checked on its
own, so a second incomplete section fails; sections inside HTML comments,
backtick or tilde fences, or indented code do not count; free-form
deferral/unknown placeholders (`pending determination later`,
`to be determined later`, `سيتم تحديده فيما بعد`, `will decide later`,
`يحدد فيما بعد`, `nobody`, `لا مالك له`, diacritic variants) fail, while
real values merely containing those words still pass; duplicate
`owner:`/`next:` fields in one item fail closed as ambiguous.
Exit 0 = split complete, 1 = deficiencies, 2 = unreadable / no argument.

Run: `python3 not_tested_completeness_guard.py <file>`
Tests: `python3 -m unittest -v`

NOT TESTED:
- BLOCKED: non-implementer re-review by Muse 13, Leader acceptance, I-00 gate, merge and CI, since 2026-12-28; owner: Muse 13 then Leader; next: re-review verdict, then acceptance and I-00
- NOT DONE YET: production/CI wiring and multi-message split sections; owner: Leader; next: name a later slice if needed
