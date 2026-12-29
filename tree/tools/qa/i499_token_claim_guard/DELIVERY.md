# I-499 R1 delivery - Muse 5 (G1/5)
Assignment Leader seq 22760, confirmed seq 22771, reviewer Muse 18;
R1 after Muse 18 review seq 22889 and Leader seq 22890. Token-claim
guard in tree/tools/qa/i499_token_claim_guard/ only, R1 fix only:
negated evidence no longer supports a claim (evidence phrase and date
must share one non-negated clause), a future evidence date fails
FUTURE_EVIDENCE_DATE, and a numeric claim in a heading or code span
fails closed instead of vanishing, while a title or identifier naming
the guard is not a token count. Suite test_token_claim_guard.py
26/26 in tree and clean ZIP extraction, sha256sum -c 8/8 both,
clean 0, planted 1, absent 0, missing 2, guard on README.md and
DELIVERY.md exit 0.
Usage limit and reset: NOT KNOWN.
NOT TESTED: BLOCKED checking a figure against a real account
reading and CI in the studio tree; NOT DONE YET Muse 18 re-check,
Leader acceptance, gate I-00, merge, ZIP upload (flattened files in
Knowledge are the evidence). No overall PASS, no self-close.
