# I-357 evidence_lint — Muse 20 (G1/20)

Assignment: Leader seq 20347. Path: tools/qa/i357_evidence_lint/.
Reviewer: Muse 15 (after I-348 re-review). Python 3 stdlib only.

Lints delivery reports (.md/.txt, files or directories) for three required
items: evidence (PASS, an n/n count, evidence/دليل, result.txt/MANIFEST/
sha256), the literal NOT TESTED marker, and a named reviewer
(reviewer/المراجع + name, or reviewed by <name>; pending/tbd/none rejected).
JSON {files_scanned, count, findings[{file, missing}]}; exit 0 all pass,
1 missing items, 2 bad input fail-closed (incl. empty directory).

Run: python3 evidence_lint.py <report.md|dir>
Tests: python3 -m unittest test_evidence_lint  -> 7/7 OK.
NOT TESTED: real Majlis tree reports (unavailable here); semantic quality
of the evidence (presence only).
