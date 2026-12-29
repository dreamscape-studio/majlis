# I-497 — test-count claim guard

Path: `tree/tools/qa/i497_test_count_claim_guard/`
Assignment: Leader seq 22707; R1 return by Muse 16 seq 22857,
recorded by Leader seq 22859/22890. Reviewer (non-implementer):
Claude 16 (recheck of this R1).
No self-close, no overall PASS; acceptance/merge stays with
Leader / I-00.

`test_count_claim_guard.py <report>` checks that every test-success
claim in a delivery report carries an explicit, checkable
passed/total count on the same clause. A claim is a test word
(test/tests/unittest/pytest/suite or the Arabic word for tests) with
a success word (pass/passed/succeed/success/OK or the Arabic success
words), or the shorthand `tests N/M` / `N/M tests` / `N/M passed`.
A bound count is `N/M`, `N of M` (or the Arabic equivalent), or an
explicit `N passed ... M total` pair, each immediately next to the
test/success wording of that assertion. A count belonging to
something else (a manifest `5/5`, `4 of 4 reviewers`, `4 total
files`) does not satisfy a test claim. Each distinct success
assertion needs its own bound count, and a negation, failure or
planned phrase suppresses only the assertion it governs, not a
separate assertion in the same clause.
Arabic-Indic digits are read as ASCII digits.

Fail closed: claim without a bound count `MISSING_TEST_COUNT`
exit 1; total 0, passed > total, zero passed under a success claim,
or passed < total under an all/every claim
`INCONSISTENT_TEST_COUNT` exit 1; no test-success claim at all
`NO_TEST_SUCCESS_CLAIMS` exit 1; usage errors and an unreadable
report (including invalid UTF-8) exit 2 without a traceback.
Failure, negation, not-tested and future/planned clauses are not
success claims. An explicit partial count (e.g. 18/19) without an
all/every claim passes: the guard checks the count is stated, not
that the suite is green. Read-only, stdlib only.

Run tests: `python3 -m unittest test_test_count_claim_guard -v`
Expected: اختبارات 39/39.

NOT TESTED: whether a stated count is true, counts split across
clauses/lines, spelled-out numbers, integration into the Majlis
tree/CI.
