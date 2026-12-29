# I-498 Knowledge-upload claim guard

Read-only stdlib guard in `tree/tools/qa/i498_knowledge_upload_claim_guard/`.
A report line claiming a ZIP or files reached Knowledge
(Arabic or English) must carry a checkable filename plus a size
(bytes/بايت/KB/MB, Arabic-Indic digits normalized) or a SHA-256 (full
64-hex, or labelled truncated) on the claim line, or on the immediately
following labelled line (`file:`/`evidence:`/`الملف:`/`الدليل:` ...).
Negation counts only when it governs the upload phrase itself
(لم يُرفع، بلا رفع، not uploaded, pending upload); markers elsewhere
on the line (NOT TESTED, BLOCKED, claiming, verifying) never mask an
unsupported claim and fail closed (R1, Muse 5 review seq 22825). Each
claim phrase on a line is judged on its own clause: a negation about
another item (pending upload of the report, no upload evidence, the
report was not uploaded, التقرير لم يُرفع) beside an unsupported claim
does not mask it, and filename/size evidence in one clause does not
cover a claim in another (R2, Muse 5 review seq 22923). A report with
no upload claim fails closed.

Run: `python3 knowledge_upload_claim_guard.py <report.md>`; exit 0 clean,
1 violations (`MISSING_FILENAME`, `MISSING_SIZE_OR_SHA256`,
`NO_KNOWLEDGE_UPLOAD_CLAIM`), 2 unreadable (absent/empty/bad UTF-8),
no traceback. It checks claim shape only, never that the upload happened.

Tests: `python3 -m unittest -q`. Examples: `examples/clean/REPORT.md`
exit 0, `examples/planted/REPORT.md` exit 1, `examples/absent/REPORT.md`
(no claim) exit 1, absent file exit 2.

NOT TESTED:
- BLOCKED: real Knowledge contents/CI in the Majlis tree, Leader
  acceptance and gate I-00.
- NOT DONE YET: verifying a named file actually exists in the stored copy or
  that its stated size/hash matches the stored copy; claims split over
  more than the next labelled line.
