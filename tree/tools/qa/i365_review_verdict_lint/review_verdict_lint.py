#!/usr/bin/env python3
"""Lint a review report for its required evidence fields.

Stdlib only, read-only. A report must state, in Arabic or English:
  * a verdict (قبول / إرجاع / رفض / ACCEPT / RETURN / REJECT),
  * a manifest count as N/N near مانيفست/manifest,
  * a test count as N/N near اختبارات/tests/unittest,
  * a NOT TESTED section.
Missing any field is a violation (fail closed); an incomplete count
(N<M, or a zero denominator) is also a violation. Empty, unreadable,
or non-UTF-8 input exits 2. Exit 0 = pass, 1 = violations, 2 = bad
input. JSON verdict on stdout; report text is never echoed.

Count assignment (R1 fix): every N/N count is assigned to at most one
field word and every field to at most one count. A count's candidates
are a field word before it on the same line (word-before-count, gap
up to 30 non-digit chars with no other field word in between) and a
field word right after it (count-before-word, spaces only). The
nearest candidate wins, word-before-count breaks ties, and a field
that already owns a count cannot claim another -- so an adjacent
count claimed by one field is never stolen as the other field's
count, while legitimate count-before-word forms still work.
"""
import json
import re
import sys

VERDICT = re.compile(
    r"(قبول|إرجاع|ارجاع|رفض|حكم\s*[:：]|verdict\s*[:：]|\bACCEPT(?:ED)?\b|\bRETURN(?:ED)?\b|\bREJECT(?:ED)?\b)",
    re.IGNORECASE,
)
FIELDS = {
    "MANIFEST": re.compile(r"مانيفست|manifest", re.IGNORECASE),
    "TESTS": re.compile(r"اختبارات|unittest|tests?", re.IGNORECASE),
}
COUNT = re.compile(r"(\d+)\s*/\s*(\d+)")
NOT_TESTED = re.compile(r"NOT\s+TESTED", re.IGNORECASE)


class BadInput(Exception):
    pass


def _assigned_counts(text):
    """Return {field: (n, m)} assigning each count to one field only."""
    words = []  # (start, end, field)
    for field, pattern in FIELDS.items():
        for m in pattern.finditer(text):
            words.append((m.start(), m.end(), field))
    words.sort()
    assigned = {}
    for count in COUNT.finditer(text):
        candidates = []  # (gap, tiebreak, field); tiebreak 0 = word first
        for start, end, field in words:
            if end <= count.start():
                gap_text = text[end:count.start()]
                if (len(gap_text) <= 30 and "\n" not in gap_text
                        and not any(f.search(gap_text) for f in FIELDS.values())):
                    candidates.append((len(gap_text), 0, field))
            elif start >= count.end():
                gap_text = text[count.end():start]
                if gap_text and not gap_text.strip(" \t"):
                    candidates.append((len(gap_text), 1, field))
        for _gap, _tie, field in sorted(candidates):
            if field not in assigned:
                assigned[field] = (int(count.group(1)), int(count.group(2)))
                break
    return assigned


def check(text):
    if not isinstance(text, str) or not text.strip():
        raise BadInput("report is empty")
    violations = []
    if not VERDICT.search(text):
        violations.append({"code": "MISSING_VERDICT"})
    assigned = _assigned_counts(text)
    for code in ("MANIFEST", "TESTS"):
        found = assigned.get(code)
        if found is None:
            violations.append({"code": f"MISSING_{code}_COUNT"})
        elif found[1] == 0 or found[0] != found[1]:
            violations.append(
                {"code": f"INCOMPLETE_{code}_COUNT", "count": f"{found[0]}/{found[1]}"}
            )
    if not NOT_TESTED.search(text):
        violations.append({"code": "MISSING_NOT_TESTED"})
    return violations


def main(argv):
    if len(argv) < 2:
        print(json.dumps({"verdict": "ERROR", "error": "usage: review_verdict_lint.py REPORT...|-"}))
        return 2
    reports = []
    try:
        for path in argv[1:]:
            if path == "-":
                text = sys.stdin.read()
            else:
                with open(path, encoding="utf-8") as fh:
                    text = fh.read()
            violations = check(text)
            reports.append({"report": path, "violations": violations})
    except (OSError, UnicodeDecodeError, BadInput) as exc:
        print(json.dumps({"verdict": "ERROR", "error": str(exc)}, ensure_ascii=False))
        return 2
    bad = [r for r in reports if r["violations"]]
    print(json.dumps(
        {"verdict": "FAIL" if bad else "PASS", "reports": reports},
        ensure_ascii=False,
    ))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
