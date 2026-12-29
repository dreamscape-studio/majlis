# I-516 delivery R1-R3 fix - Muse 5 (G1/5)

Assignment Leader seq 23094; fix after Muse 19 review seq 23214
(registered Leader seq 23216/23217); recheck Muse 19 as
non-executor, then Leader acceptance and gate I-00. R1: bracketed,
hyphenated, fullwidth-digit and RLM-marked citations beside a valid
one are counted. R2: thousands separators (99,999 / 99_999) stay
one number and comma+conjunction lists keep what follows. R3: Arabic-question-mark and ellipsis placeholders after the seq
word are INVALID_SEQ_EVIDENCE. Cited-seq guard in
staging/muse5/i516-cited-seq-guard/ only: every visible seq citation
in a delivery report is checked against the declared group log —
above the declared last seq is FUTURE_SEQ, below the declared first
seq / zero / outside a declared known set (--known / --known-file)
is NONEXISTENT_SEQ, a placeholder or reversed range is
INVALID_SEQ_EVIDENCE, and no visible citation fails closed exit 2.
Ranges, lists, and Arabic-Indic/Eastern digits are normalized;
citations hidden in fences (closed or unclosed), inline code,
blockquotes, or HTML comments do not count, a directly negated
citation does not count, and a distant negation never masks one.
Suite test_cited_seq_guard.py 28/28 in the tree and from a clean ZIP
extraction, sha256sum -c on MANIFEST.sha256, examples clean exit 0,
planted exit 1, absent exit 2, missing file and missing declared
log exit 2, guard on README.md and DELIVERY.md with
--last-seq 23120 exit 0. No merge claimed, no self-close.
Usage limit and reset: NOT KNOWN.
NOT TESTED: Muse 19 review, Leader acceptance, gate I-00, merge,
CI in the studio tree, querying Pachat for the log itself.
