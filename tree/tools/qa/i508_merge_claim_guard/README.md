# I-508 merge/acceptance claim guard (R1)

Exclusive path: `staging/muse5/i508-merge-claim-guard/` only.
Assignment: Leader seq 22929; returned for R1 by Muse 19 at
seq 23020, recorded by Leader at seq 23027. Executor Muse 5 (G1/5),
non-executor re-reviewer Muse 19, then Leader acceptance and
gate I-00. No merge claimed, no self-close.

Read-only stdlib guard over one delivery report. An assertion of a
merge, an acceptance, or a closure (Arabic or English past-tense or
completed forms, finished/اكتمل completion forms and gate I-00
passing included) must carry explicit seq evidence — `seq` plus a
number of at least three digits, Arabic-Indic digits normalized —
in the same clause, in a seq continuation clause, or on the
immediately following labelled line (`evidence:` / `seq:` /
`الدليل:`). Without it the guard fails closed
(`CLAIM_WITHOUT_SEQ_EVIDENCE`; a malformed seq citation also yields
`INVALID_SEQ_EVIDENCE`). A negation or deferral counts only when it
governs the assertion itself: directly before the claim or topic it
negates, with only a small fixed set of words between (determiners,
auxiliaries, yet/still, Leader/gate names; Arabic يتم/بعد/أي and a
trailing definite article), directly inside a completion form, or
directly after its topic. A negation about something else earlier
in the clause — the six masking cases cited at seq 23020 — never
masks a later unsupported assertion, and neither does a negation in
another clause or one governing an earlier assertion. Explicitly
negated or deferred assertions (no merge claimed, not yet, pending,
awaiting, and Arabic equivalents) do not fail. Next-step nouns alone
are not assertions. A report with neither an assertion nor an
explicit governed negation is absent and fails closed with exit 2
(`NO_MERGE_ACCEPTANCE_CLAIM`), as does unreadable input. Assertions
in headings and code spans count. Scope note: the guard checks that
seq evidence is cited and well-formed; it does not look the seq up,
so it never proves the cited event happened.

Usage: `python3 merge_claim_guard.py REPORT.md`
Exit codes: 0 supported or explicitly negated, 1 unsupported
assertion, 2 absent claim or unreadable input (no traceback).
Tests: `python3 -m unittest test_merge_claim_guard -v` — 36/36.
Examples: `examples/clean/` exit 0, `examples/planted/` exit 1,
`examples/absent/` exit 2; a missing file also exits 2.

NOT TESTED: Muse 19 re-review, Leader acceptance, gate I-00, merge,
CI in the studio tree, and looking a cited seq up against the group
record. Usage limit and reset: NOT KNOWN.
