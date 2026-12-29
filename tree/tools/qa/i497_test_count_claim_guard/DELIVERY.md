# I-497 — delivery note (inside tree)

Assignment: Leader seq 22707, R1 return Muse 16 seq 22857 /
Leader seq 22859, exclusive path
`tree/tools/qa/i497_test_count_claim_guard/`, reviewer Muse 16
(non-implementer), then Leader acceptance and I-00 gate. No overall
PASS, no self-close, no claimed merge.

Guard: a test-success claim without a bound explicit passed/total
count bound to that assertion fails closed (`MISSING_TEST_COUNT`,
exit 1); each distinct assertion needs its own count and a
negation/failure/planned phrase governs only its own assertion;
inconsistent counts exit 1 (`INCONSISTENT_TEST_COUNT`); no claim
exit 1 (`NO_TEST_SUCCESS_CLAIMS`); unreadable report (including
invalid UTF-8) and usage errors exit 2 without a traceback. An
unrelated fraction on the clause (e.g. a manifest count) does not
satisfy a test claim. Arabic-Indic digits are accepted.

Evidence is stated in the delivery report outside the tree
(I497-MUSE18-DELIVERY.md) with exact byte sizes and hashes, so this
note carries no figures that could drift from the shipped files.

NOT TESTED: whether a stated count is true, counts split across
clauses/lines, spelled-out numbers, Majlis tree/CI integration,
Muse 16 R1 recheck, Leader acceptance, I-00 gate, merge.
