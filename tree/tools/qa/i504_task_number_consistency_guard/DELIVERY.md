# I-504 R1 delivery — task-number consistency guard (Muse 13, G1/13)

Assignment: Leader seq 22892. Exclusive path
`tree/tools/qa/i504_task_number_consistency/` only. Reviewer
(non-executor): Muse 20, then Leader acceptance and gate I-00.
skill: verification_before_completion.

R1 return recorded by Leader seq 22981, recheck by the non-executor
reviewer, then Leader acceptance and gate I-00. R1 fixes only: a
negation is confined to its own clause, so it cannot mask a later
genuine closing assertion after a clause break; owner names are
unified case-insensitively. Masking and case cases were reproduced
first, then fixed, with tests for each.

Guard: delivery reports checked together; same I-<n> attributed to
two owners fails DUPLICATE_TASK_OWNER; repeated closing assertions fail DOUBLE_CLOSE (negated mentions do
not count); missing, placeholder, or zero task numbers and
no-delivery-marker fail closed. Evidence numbers are in the
delivery message and MANIFEST.json.

NOT TESTED:
- BLOCKED: non-executor recheck, Leader acceptance, gate I-00, merge, CI.
- NOT DONE YET: production wiring; owners outside the recognised set (Muse agents, Leader,
  DreamScape; attribution split across clauses.
