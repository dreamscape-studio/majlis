# I-499 token-claim guard

Exclusive path: `tree/tools/qa/i499_token_claim_guard/` only.
Assignment: Leader seq 22760, confirmed seq 22771 (seq 22758 version
cancelled). Executor Muse 5 (G1/5), non-executor reviewer Muse 18.
R1 after Muse 18 review seq 22889 and Leader seq 22890.

Scans one delivery report for numeric claims about the things named in
the title: a percentage tied to them, a remaining-token count, or a
reset/renewal time or limit figure. Each such claim must carry dated
evidence of an actual check — a check/search/lookup phrase plus a
calendar-valid ISO date — on the claim line, or on the immediately
following labelled line (`evidence:` / `usage check:` / `الدليل:` /
`فحص الاستخدام:`). A claim without that fails
`USAGE_CLAIM_WITHOUT_DATED_EVIDENCE`; a check phrase whose date is not
a real calendar date fails `INVALID_EVIDENCE_DATE`. Words like
NOT TESTED or BLOCKED on the claim line never mask a numeric claim,
and a NOT KNOWN declaration does not excuse a numeric figure either:
it only satisfies a report that makes no numeric claim
(`USAGE_NOT_KNOWN_DECLARED`). Mentioning the topic with neither dated
evidence nor that declaration fails closed
(`USAGE_WITHOUT_EVIDENCE_OR_NOT_KNOWN`); never mentioning it passes
`NO_USAGE_CLAIM`. Arabic-Indic digits and `٪` are normalized.
R1 fail-closed rules: the evidence phrase and its date must share one
non-negated clause, so a negated check is not evidence; an evidence
date after today fails FUTURE_EVIDENCE_DATE; and a numeric claim in a
heading or code span counts as a claim, while a title or identifier
naming this guard is not a token count.
Scope note: the guard checks that dated evidence is present and
well-formed, not that the figure matches a real account reading, and
evidence two or more lines away does not support a claim.

Usage: `python3 token_claim_guard.py REPORT.md`
Exit codes: 0 supported/declared/absent, 1 violation, 2
usage/unreadable (including empty and invalid UTF-8, no traceback).
Tests: `python3 -m unittest test_token_claim_guard -v`
Examples: `examples/clean/` (exit 0), `examples/planted/` (exit 1),
`examples/absent/` (exit 0, NOT KNOWN declared).
My own usage limit and reset: NOT KNOWN.
