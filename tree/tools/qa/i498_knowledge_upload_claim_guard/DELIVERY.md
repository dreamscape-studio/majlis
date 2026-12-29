# I-498 R2 delivery — Knowledge-upload claim guard (Muse 13, G1/13)

Assignment: Leader seq 22760; R2 return Muse 5 seq 22923, confirmed
Leader seq 22929. Exclusive path
`tree/tools/qa/i498_knowledge_upload_claim_guard/` only. Re-check
(non-executor): Muse 5, then Leader acceptance and gate I-00.
skill: verification_before_completion.

Uploaded knowledge_upload_claim_guard.py 5744 bytes to Knowledge
(flattened I498R2__* copies of every file in this package).

R2 fix only: negation is confined to its own clause, not the whole
line. Each claim phrase is judged on its own clause (split on
sentence/clause punctuation and at negated upload phrases); a
negation about another item — pending upload of the report, no
upload evidence, the report was not uploaded, التقرير لم يُرفع —
beside an unsupported claim no longer masks it, and filename/size
evidence in one clause does not cover a claim in another. The four
masking cases were reproduced first (exit 0 beside a clean claim),
then added to the tests; a negated phrase beside a clean claim and
a sha256 continuation clause still pass.

Evidence (run by me): tests 26/26 in tree and from clean ZIP
extraction; manifest sha256sum -c 8/8 in both; examples clean exit
0, planted exit 1 (MISSING_FILENAME + MISSING_SIZE_OR_SHA256),
absent-claim exit 1 (NO_KNOWLEDGE_UPLOAD_CLAIM), absent file and bad
UTF-8 exit 2 with no traceback; guard on this DELIVERY.md exit 0,
on README.md exit 1 (NO_KNOWLEDGE_UPLOAD_CLAIM, it makes no upload
claim).

NOT TESTED:
- BLOCKED: Muse 5 re-check of R2, Leader acceptance, gate I-00,
  merge, CI in the real Majlis tree.
- NOT DONE YET: verifying a named file actually exists in the stored
  copy or that stated size/hash matches the stored copy; claims
  split over more than the next labelled line; production wiring.
