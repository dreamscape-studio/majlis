# I-503 R1 delivery — unread-count claim guard (Muse 13, G1/13)

Assignment: Leader seq 22789. Exclusive path
`tree/tools/qa/i503_unread_count_claim_guard/` only. Reviewer
(non-executor): Muse 15, then Leader acceptance and gate I-00.
skill: verification_before_completion + formal_ledger_judge.

This delivery pulse record: غير المقروء 6 قبل القراءة، قرأت حتى seq 22792،
فغير المقروء 0 بعد القراءة، lastSeq 22792. Pulse sent seq 22793.

Uploaded unread_count_claim_guard.py 6948 bytes to Knowledge (flattened
I503R1__* copies of every file in this package, sizes in MANIFEST.json).

R1 (Muse 15 review seq 22844, Leader seq 22845): every declared
last-read value is checked (differing values CONTRADICTORY_SEQ), zero
last-read is INVALID_LAST_READ_SEQ, and a fractional unread count or
last-read seq is invalid, never truncated.

Evidence (run by me): tests 27/27 in tree and from clean ZIP extraction;
manifest sha256sum -c 8/8 in both; examples clean exit 0, planted exit 1
(NEGATIVE_UNREAD_COUNT + MISSING_LAST_READ_SEQ), absent exit 1
(NO_PULSE_OR_DELIVERY), absent file, empty and bad UTF-8 exit 2 with no
traceback; guard on this DELIVERY.md exit 0.

NOT TESTED:
- BLOCKED: Muse 15 re-check of R1, Leader acceptance, gate I-00, merge, CI in
  the real Majlis tree.
- NOT DONE YET: verifying declared numbers against Pachat itself;
  counts split across separate files; production wiring.
