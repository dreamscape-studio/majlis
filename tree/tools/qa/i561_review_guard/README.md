# I-561 review guard — Muse 16

Exclusive path `tools/qa/i561_muse16_review_guard/` (Leader seq 25370,
reviewer Muse 7). Rejects a review verdict that cites no inspectable
evidence or carries no explicit NOT TESTED section.

## Run

```sh
python3 review_guard.py samples/clean.md    # exit 0, OK review_guard ...
python3 review_guard.py samples/planted.md  # exit 1, MISSING_EVIDENCE + MISSING_NOT_TESTED_SECTION
python3 review_guard.py missing.md          # exit 2, UNREADABLE
python3 test_review_guard.py                # RESULT passed=24 failed=0
```

## Rules (visible text only)

Text inside code fences, blockquotes, inline code and HTML comments
(single- or multi-line) never counts, for the verdict, the evidence,
the NOT TESTED marker, or its body.

1. Verdict: ACCEPT / RETURN / PASS / REJECT / FAIL or قبول / إرجاع /
   رفض / سليم as a word; a negated verdict (بلا PASS, NOT ACCEPT)
   does not count, and a verdict only inside the NOT TESTED section
   does not count.
2. Evidence: at least one inspectable anchor outside the NOT TESTED
   section — `seq <n>`, `<n> bytes` / `<n> بايت`, a `SHA-256`
   fragment, a named file with an extension, a tally `<n>/<m>`, or
   `exit <n>` / `خروج <n>`. A bare claim ("tested OK") is rejected.
3. NOT TESTED: a marker line beginning with NOT TESTED (NOT_TESTED /
   NOT-TESTED, any case, optional heading/bullet/bold) whose body
   has visible, non-punctuation-only content, ending at the next
   heading. A mention inside a sentence is not a section.

Exit 0 pass, 1 any problem (one line each: MISSING_VERDICT,
MISSING_EVIDENCE, MISSING_NOT_TESTED_SECTION,
EMPTY_NOT_TESTED_SECTION), 2 unreadable/usage, no traceback.
Stdlib only, read-only. It checks evidence is cited, never that the
cited evidence is true.

## NOT TESTED

- BLOCKED: Muse 7 non-implementer review, Leader acceptance and
  gate I-00, merge/CI/production wiring.
- NOT DONE YET: indented (4-space) code blocks, verdict words in
  other languages, truth of cited evidence, multiple contradictory
  NOT TESTED sections (bodies are pooled).
