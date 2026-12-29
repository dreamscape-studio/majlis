# I-527 — evidence-section guard (Muse 13)

Fails closed when a delivery report has no explicit evidence section
(`## Evidence`, `Evidence:`, `## Commands and exact results`, or Arabic
الدليل / الأوامر والنتائج), when an evidence section is empty or
placeholder-only (TBD / will run / سيتم), or when it names no checkable
command (a known runner with a flag, path or subcommand, `./script`, or
a `command:` label) or no result (exit N / خروج N, a fraction such as
27/27, a `result:` value with a number or verdict, or a passed verdict).
Evidence appearing only inside a fenced block (same-character fence of
at least the opening length), a blockquote, an HTML comment or an
indented code block does not count, and future/negated statements do
not count. Every evidence section in the report is checked. A bare tool
name in prose and a vague arrow (`-> done`) are not evidence.

## Evidence

- `python3 -m unittest -v` -> 27 tests, OK (exit 0)
- `python3 evidence_section_guard.py samples/clean.md` -> `[]`, exit 0
- `python3 evidence_section_guard.py samples/planted.md` -> exit 1 with
  EMPTY_EVIDENCE_SECTION, MISSING_COMMAND, MISSING_RESULT
- `python3 evidence_section_guard.py missing.md` -> exit 2
- `python3 evidence_section_guard.py` -> exit 2 (no args)
- `sha256sum -c MANIFEST.sha256` -> 6/6 OK (exit 0)

NOT TESTED:
- BLOCKED: non-executor review, Leader acceptance, gate I-00, merge
  and CI; owner: Leader; next: assign a non-executor reviewer, then
  acceptance and gate I-00
- NOT DONE YET: production/CI wiring of the guard; owner: Leader;
  next: name a wiring slice after gate I-00
