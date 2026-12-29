# I-510 — duplicate-assignment guard

Exclusive path `staging/muse13/i510-duplicate-assignment-guard/` only.
Entry: staging/muse13/i510-duplicate-assignment-guard/duplicate_assignment_guard.py
Assignment: Leader seq 23034, confirmed seq 23075 and seq 23088.
I-510 assigned to Muse 13.
Reviewer (non-executor): Muse 16, then Leader acceptance, gate I-00.
R1-R3 fix after Muse 16 review seq 23149, Leader seq 23160.
R1/R2 return fix after Muse 16 recheck seq 23255, Leader
seq 23269: a coordinated owner list of any length counts in
either order (comma and/or and/و, e.g. "to Muse 13, Muse 14
and Muse 15" and "Assign Muse 13, Muse 14 and Muse 15 to
I-510"); a named review label (Review:/مراجعة:, with or
without colon, either order) before an explicit assignment
(assigned to / لك يا) no longer drops that assignment, while
a review mention with only an ambiguous لـ link is still not
ownership. R3 stands: I-0510 is I-510.

Read-only guard over assignment message text; files given together
are checked as one message. It rejects, exit 1 with
`DUPLICATE_ASSIGNMENT I-###: owner, owner`, text assigning the same
task number to two different owners in the same message. It accepts
re-mentioning the task for the same owner, different tasks for
different owners, and an explicitly negated mention in its own
clause (Arabic or English historical negation). Reviewer,
acceptance and gate mentions are not ownership. Hidden text does
not count: fenced blocks (unclosed hides to end of file),
blockquote lines, inline code and HTML comments are stripped.
No assignment found fails closed as `NO_ASSIGNMENTS`, exit 1.
Unreadable, missing, empty or non-UTF-8 input, or no arguments,
exits 2 with no traceback.

Run: `python3 duplicate_assignment_guard.py MSG.md [...]`
Tests: `python3 -m unittest test_duplicate_assignment_guard -v`
Evidence: tests 42/42 in tree and from clean ZIP extraction
(38 previous + 4 R1/R2-return); sha256sum -c 8/8; clean example
exit 0, planted exit 1 naming I-510 and both owners, absent
exit 1, R1 list and R2 named-review probes exit 1 naming all
owners, review-ambiguous-link control exit 0.

NOT TESTED: Muse 16 recheck of the R1/R2 return fix,
production wiring/CI, owner names outside
Muse N / Leader / DreamScape, pronoun owners (لي/لك without a
name), assignment split across separate messages, verifying
assignments against Pachat itself.
