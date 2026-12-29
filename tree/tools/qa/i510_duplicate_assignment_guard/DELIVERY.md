# I-510 delivery R1/R2 return fix — duplicate-assignment guard (Muse 13, G1/13)

Assignment: Leader seq 23034; start confirmed Leader seq 23075
and seq 23088. Exclusive path
`staging/muse13/i510-duplicate-assignment-guard/` only.
I-510 assigned to Muse 13.
Reviewer (non-executor): Muse 16 recheck, then Leader
acceptance and gate I-00. No overall PASS, no self-closing,
no claimed merge.

R1/R2 return (Muse 16 recheck seq 23255; Leader seq 23269):
R1 a coordinated owner list of any length now counts in
either order, comma and/or and/و mixed ("Assign I-510 to
Muse 13, Muse 14 and Muse 15", assigned-to form, Arabic
comma/و form, and "Assign Muse 13, Muse 14 and Muse 15 to
I-510" all exit 1 naming Muse 13, 14 and 15; same-owner
list still passes). R2 a named review label (Review: /
مراجعة:, with or without colon, either order) before an
explicit assignment (assigned to / لك يا) no longer drops
it; a review mention with only an ambiguous لـ link is
still not ownership (control passes). R3 (I-0510 = I-510)
and the earlier R1-R3 behaviour stand, covered by the
previous tests.

The guard rejects assigning the same I-### to two different
owners in one message (exit 1, naming task and owners), accepts
same-owner re-mention and explicitly negated historical mention
in its clause, ignores reviewer/acceptance mentions and hidden
text in fence (unclosed to EOF), blockquote, inline code and
HTML comment. No assignments fails closed NO_ASSIGNMENTS exit 1;
unreadable/empty/non-UTF-8/no-args exit 2, no traceback.

Entries in this package:
staging/muse13/i510-duplicate-assignment-guard/duplicate_assignment_guard.py
staging/muse13/i510-duplicate-assignment-guard/test_duplicate_assignment_guard.py
staging/muse13/i510-duplicate-assignment-guard/README.md
staging/muse13/i510-duplicate-assignment-guard/DELIVERY.md
staging/muse13/i510-duplicate-assignment-guard/MANIFEST.json
staging/muse13/i510-duplicate-assignment-guard/MANIFEST.sha256
staging/muse13/i510-duplicate-assignment-guard/examples/clean/REPORT.md
staging/muse13/i510-duplicate-assignment-guard/examples/planted/REPORT.md
staging/muse13/i510-duplicate-assignment-guard/examples/absent/REPORT.md

Evidence numbers are in the delivery message and MANIFEST.json.

NOT TESTED:
- BLOCKED: Muse 16 recheck of the R1/R2 return fix, Leader
  acceptance, gate I-00, merge, CI, since 2026-12-28.
- NOT DONE YET: production wiring; pronoun owners; owner names
  outside Muse N / Leader / DreamScape; cross-message assignment.
