#!/usr/bin/env python3
"""I-497: verify test-success claims carry an explicit passed/total count.

A claim is a clause that says tests succeeded: a test word
(test/tests/unittest/pytest/suite, or the Arabic word for tests)
together with a success word (pass/passed/succeed/success/OK, or the
Arabic success words), the shorthand ``tests N/M`` / ``N/M tests``,
or ``N/M passed``. Every claim must carry a bound, checkable count bound
to that assertion itself: ``N/M``, ``N of M`` / the Arabic ``N min M``,
or an explicit ``N passed ... M total`` pair, each immediately next to
the test/success wording. A count belonging to something else (a
manifest ``5/5``, ``4 of 4 reviewers``, ``4 total files``) does not
satisfy a test claim. Each distinct success assertion needs its own
bound count, and a negation/failure/planned phrase only suppresses
the assertion it governs, not a separate assertion in the clause.
Arabic-Indic digits are read as ASCII digits.

Fail closed: a claim without a bound count is MISSING_TEST_COUNT
(exit 1); a bound count with total 0, passed > total, zero passed
under a success claim, or passed < total under an all/every claim is
INCONSISTENT_TEST_COUNT (exit 1); a report with no test-success claim
at all is NO_TEST_SUCCESS_CLAIMS (exit 1). Failure, negation,
not-tested and future/planned clauses are not success claims. Usage
errors and an unreadable report (including invalid UTF-8) exit 2
without a traceback. Whether the stated count is true is NOT TESTED
here. Read-only, stdlib only.
"""
import argparse
import re
import sys
from pathlib import Path

_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
_MARKS = re.compile(r"[ً-ٰٟـ]")

TEST_WORD = r"(?:tests?|unittest|pytest|test\s+suite|suite|الاختبارات|اختبارات|اختبار(?:ا)?)"
SUCCESS_WORD = (
    r"(?:pass(?:ed|es|ing)?|succeed(?:ed|s)?|success(?:ful|fully)?|green|ok|"
    r"نجح(?:ت|وا)?|ناجح(?:ة|ات|ون|ا)?|نجاح|اجتاز(?:ت|وا)?|اجتياز|خضراء|مرت\s+بنجاح)"
)
TEST_RE = re.compile(rf"(?<![\w]){TEST_WORD}(?![\w])", re.IGNORECASE)
SUCCESS_RE = re.compile(rf"(?<![\w]){SUCCESS_WORD}(?![\w])", re.IGNORECASE)
ALL_RE = re.compile(r"(?<![\w])(?:all|every|كل|جميع|كافة)(?![\w])", re.IGNORECASE)

# Words allowed between a test/success word and its bound fraction.
_FILLER = (
    r"(?:[\s:=()\-—✅✔]+|\s+(?:مزروعة|معزولة|محلية|ناجحة|ناجح|نجاح|نجحت|اجتازت|"
    r"passed|passing|passes|success\w*|ok|planted|isolated|local)\b)*\s*"
)
_FRAC = r"(\d+)\s*/\s*(\d+)"
BOUND_PATTERNS = [
    # tests 19/19 / اختبارات مزروعة 19/19 / passed 19/19
    re.compile(rf"(?<![\w])(?:{TEST_WORD}|{SUCCESS_WORD})(?![\w]){_FILLER}{_FRAC}",
               re.IGNORECASE),
    # 19/19 tests / 19/19 passed / 19/19 ناجحة
    re.compile(rf"{_FRAC}{_FILLER}(?<![\w])(?:{TEST_WORD}|{SUCCESS_WORD})(?![\w])",
               re.IGNORECASE),
]
_OF = r"(\d+)\s+(?:من\s+أصل|من|of)\s+(\d+)"
OF_BOUND_PATTERNS = [
    # tests 19 of 19 / نجحت 19 من 19 / passed 19 of 19
    re.compile(rf"(?<![\w])(?:{TEST_WORD}|{SUCCESS_WORD})(?![\w]){_FILLER}{_OF}",
               re.IGNORECASE),
    # 19 of 19 tests / 19 من 19 اختبارا / 19 of 19 passed
    re.compile(rf"{_OF}{_FILLER}(?<![\w])(?:{TEST_WORD}|{SUCCESS_WORD})(?![\w])",
               re.IGNORECASE),
]
# A passed/total pair is bound only when neither number is claimed by
# another noun: "4 passed review" and "4 total files" do not count.
_NOT_OTHER_NOUN = r"(?!\s+(?!(?:tests?|unittest|pytest|suite|and|out|اختبار|الاختبارات)\b)[^\W\d_])"
PAIR_PATTERNS = [
    re.compile(rf"(\d+)\s+passed\b{_NOT_OTHER_NOUN}[^.;؛]*?"
               rf"(\d+)\s+(?:in\s+)?total\b{_NOT_OTHER_NOUN}", re.IGNORECASE),
    re.compile(r"passed\s*[:=]\s*(\d+)\b[^.;؛]*?total\s*[:=]\s*(\d+)\b",
               re.IGNORECASE),
    re.compile(rf"(\d+)\s+ناجح(?:ة|ًا|ا)?\b[^.;؛]*?من\s+أصل\s+(\d+)"
               rf"{_NOT_OTHER_NOUN}"),
]

NOT_CLAIM = re.compile(
    r"(not\s+tested|n't\s+(?:pass|succeed)|did\s+not\s+(?:pass|succeed)|"
    r"tests?\s+(?:failed|failing)|"
    r"no\s+tests?\s+(?:were\s+)?(?:run|ran|passed|succeeded)|tests?\s+not\s+(?:run|passed)|"
    r"will\s+(?:run|pass)|planned|to\s+be\s+(?:run|tested)|"
    r"غير\s+مختبر|لم\s+(?:تختبر|تُختبر|تنجح|تُشغ|تشغ)|فشل(?:ت)?\s+الاختبارات|"
    r"الاختبارات\s+فشل|سنشغل|سأشغل|مخطط)",
    re.IGNORECASE,
)
CLAUSE_SPLIT = re.compile(r"[.;؛\n]")


def normalize(text: str) -> str:
    return _MARKS.sub("", text.translate(_DIGITS))


def bound_counts(clause: str) -> list[tuple[int, int, int, int]]:
    """Bound counts as (passed, total, span_start, span_end)."""
    counts: list[tuple[int, int, int, int]] = []
    for pattern in BOUND_PATTERNS + OF_BOUND_PATTERNS + PAIR_PATTERNS:
        for m in pattern.finditer(clause):
            item = (int(m.group(1)), int(m.group(2)), m.start(), m.end())
            # The same count matched from both sides (tests 19/19
            # passed) is one count, not two.
            if not any(item[0] == c[0] and item[1] == c[1]
                       and item[2] < c[3] and c[2] < item[3]
                       for c in counts):
                counts.append(item)
    return counts


SEGMENT_SPLIT = re.compile(r"[,،]|\b(?:and|but)\b|\s+لكن\s+", re.IGNORECASE)


def segments(clause: str, counts) -> list[tuple[int, int]]:
    """Split a clause into assertion segments on commas/conjunctions,
    without splitting inside a bound count (e.g. a passed/total pair
    spanning a comma)."""
    cuts = [0]
    for m in SEGMENT_SPLIT.finditer(clause):
        if any(start < m.start() < end for _, _, start, end in counts):
            continue
        cuts.extend([m.start(), m.end()])
    cuts.append(len(clause))
    spans = []
    for i in range(0, len(cuts) - 1, 2):
        if clause[cuts[i]:cuts[i + 1]].strip():
            spans.append((cuts[i], cuts[i + 1]))
    return spans or [(0, len(clause))]


def governed_success(segment: str) -> tuple[list, list]:
    """Success-word matches split into (governed by a negation/failure/
    planned phrase, free). A phrase governs only a success word it
    overlaps (did not pass, will pass) or, when it carries no success
    word of its own, an assertion with no test+success pair after it."""
    success = list(SUCCESS_RE.finditer(segment))
    negations = list(NOT_CLAIM.finditer(segment))
    governed, free = [], []
    for m in success:
        if any(n.start() <= m.start() < n.end() for n in negations):
            governed.append(m)
        else:
            free.append(m)
    if free and negations and not governed:
        # e.g. "planned tests passed" with no assertion after the
        # planned phrase other than the one it introduces is left to
        # fail closed unless a test+success pair follows the phrase.
        last_end = max(n.end() for n in negations)
        tail = segment[last_end:]
        if not (TEST_RE.search(tail) and SUCCESS_RE.search(tail)):
            governed, free = free, []
    return governed, free


def check_segment(segment: str, counts) -> tuple[bool, list[tuple[int, int]], bool]:
    """Return (is_claim, bound (passed,total) list, extra_bare_assertion)."""
    own = [(p, t) for p, t, s, e in counts]
    has_test = bool(TEST_RE.search(segment))
    _, free_success = governed_success(segment)
    has_success = bool(free_success)
    if has_test and has_success:
        claim = True
    else:
        # Shorthand: "tests 19/19", "19/19 passed", "19 of 19 tests".
        claim = bool(own and (has_test or has_success))
    if not claim:
        return False, own, False
    # Distinct assertions: free success words separated by more than
    # filler, each with its own test word, need one count apiece.
    assertions = 0
    prev_end = None
    for m in free_success:
        if prev_end is None or segment[prev_end:m.start()].strip(" \t:=()-—"):
            assertions += 1
        prev_end = m.end()
    test_words = len(TEST_RE.findall(segment))
    extra = assertions > max(1, len(own)) and test_words >= assertions
    return True, own, extra


def check(report: Path) -> tuple[int, list[str]]:
    try:
        text = report.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return 2, [f"REPORT_UNREADABLE {report}: {type(exc).__name__}"]
    lines: list[str] = []
    claims = 0
    failed = False
    for lineno, raw in enumerate(normalize(text).splitlines(), 1):
        for clause in CLAUSE_SPLIT.split(raw):
            counts = bound_counts(clause)
            for seg_start, seg_end in segments(clause, counts):
                segment = clause[seg_start:seg_end]
                own_counts = [c for c in counts
                              if seg_start <= c[2] < seg_end
                              or seg_start < c[3] <= seg_end]
                claim, own, extra = check_segment(segment, own_counts)
                if not claim:
                    continue
                claims += 1
                if not own or extra:
                    failed = True
                    lines.append(f"MISSING_TEST_COUNT line={lineno}")
                    if not own:
                        continue
                for passed, total in own:
                    if total == 0 or passed > total or passed == 0 or (
                            passed < total and ALL_RE.search(segment)):
                        failed = True
                        lines.append(
                            f"INCONSISTENT_TEST_COUNT line={lineno} "
                            f"passed={passed} total={total}")
                    else:
                        lines.append(
                            f"OK line={lineno} passed={passed} total={total}")
    if not claims:
        return 1, [f"NO_TEST_SUCCESS_CLAIMS {report.name}"]
    return (1 if failed else 0), lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify test-success claims carry a passed/total count.")
    parser.add_argument("report", help="delivery report text/markdown file")
    args = parser.parse_args(argv)
    code, lines = check(Path(args.report))
    stream = sys.stderr if code == 2 else sys.stdout
    for line in lines:
        print(line, file=stream)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
