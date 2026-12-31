#!/usr/bin/env python3
"""Read-only guard for merge/acceptance/closure claims (I-508 R1).

A delivery report that asserts a merge, an acceptance, or a closure
(Arabic or English, finished/complete forms included) must carry
explicit seq evidence in the same clause, or on the immediately
following labelled line. A negation or deferral counts only when it
governs that assertion itself: it must sit directly before the claim
or topic it negates, with only closed-class words (determiners,
auxiliaries, yet/still, Leader/gate names, Arabic يتم/بعد/أي) between
it and the claim, or directly inside a completion form. A negation
about something else earlier in the clause (not reviewed yet, no
tests failed, before review, and Arabic equivalents) never masks a
later unsupported assertion. A report with neither an assertion nor
an explicit governed negation fails closed as absent. Exit 0
supported/negated, 1 unsupported assertion, 2 absent or unreadable
input, never a traceback. It checks claim shape only: a cited seq is
not looked up, so it never proves the event happened.
"""
import json, re, sys

ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
CLAIM = re.compile(
    r"\b(merged|accepted|closed)\b"
    r"|\b(merge|acceptance|closure)\s+(?:is\s+|was\s+|has\s+|have\s+)?"
    r"(?:not\s+|never\s+)?"
    r"(?:done|complete|completed|finished|granted|approved)\b"
    r"|\b(merging|closing)\s+(?:is\s+)?(?:not\s+|never\s+)?"
    r"(?:done|complete|completed|finished)\b"
    r"|\bfinished\s+(?:the\s+)?(?:merge|merging|acceptance|closure|closing)\b"
    r"|\bgate\s+I-00\s+passed\b|\bI-00\s+passed\b"
    r"|(?<![يت])تمّ?\s+(?:ال)?(?:دمج|قبول|إغلاق)|(?:ال)?(?:دمج|قبول|إغلاق)\s+تمّ?\b"
    r"|(?:اكتمل|انتهى|مكتمل)\s+(?:ال)?(?:دمج|قبول|إغلاق)"
    r"|(?:ال)?(?:دمج|قبول|إغلاق)\s+(?:غير\s+)?(?:اكتمل|انتهى|مكتمل)"
    r"|دُمج|مدموج|قُبل|مقبول|أُغلق|مغلق|أغلق(?:ها|ه|ت)?\b",
    re.I)
TOPIC = re.compile(
    r"\b(merge|merged|merging|acceptance|accepted|closure|closed|closing"
    r"|gate\s+I-00)\b"
    r"|دمج|قبول|إغلاق|مقبول|مغلق", re.I)
# Governed negation, English: the negation/deferral word must end the
# prefix before the claim/topic, allowing only closed-class words
# between it and the claim. Anything else in between (a reviewed
# predicate, tests that failed, a review step, a task subject) means
# the negation governs that other thing, not this assertion.
GOVERNED_EN = re.compile(
    r"(?:\b(?:no|not|never|without|pending|awaiting|before|yet\s+to|still\s+to)|n't)"
    r"(?:\s+(?:the|a|an|any|yet|still|explicitly|formally|actually|really"
    r"|truly|fully|completely|is|was|were|has|have|had|been|being|be"
    r"|self|overall|final|longer|pending|awaiting|in|way|finished|completed|complete|done|claimed"
    r"|leader(?:'s)?|gate|i-00))*\s*$",
    re.I)
# Governed negation, Arabic: same adjacency rule. يتم/تتم/بعد/أي and a
# trailing definite article may sit between the negation and the
# topic (لم يتم الدمج, بانتظار القبول); a predicate or a conjunction
# in between breaks the government.
GOVERNED_AR = re.compile(
    r"(?<![؀-ۿ])(?:بلا|بدون|دون|من\s+دون|لم|لن|لا|ليس|ليست|غير|بانتظار|قبل|ما)"
    r"(?:\s+(?:يتم|تتم|بعد|أي|أيّ))*\s*(?:ال)?\s*$")
# Negation directly inside a completion form (merge not finished,
# الدمج غير مكتمل) governs that form.
INSIDE_NEGATION = re.compile(r"\b(?:not|never)\b|غير", re.I)
# A topic directly followed by its own negation/deferral (merge not
# claimed, closure pending, الدمج لم يتم) is explicitly negated.
POST_TOPIC_NEGATION = re.compile(
    r"^\s*(?:not|never)\s+(?:claimed|done|complete|completed|finished"
    r"|granted|approved|yet)\b"
    r"|^\s*(?:pending|awaiting)\b"
    r"|^\s*(?:غير|لم|لن|لا)\b",
    re.I)
SEQ = re.compile(r"\bseq\s*[:#]?\s*(\d{3,})\b", re.I)
SEQ_WORD = re.compile(r"\bseq\b", re.I)
LABEL = re.compile(
    r"^\s*[-*]?\s*(evidence|seq|الدليل|الاستشهاد)\s*[:：]", re.I)
BOUNDARY = re.compile(r"[;؛]|\.(?=\s|$)|[,،](?=\s)")


def norm(s):
    return s.translate(ARABIC_DIGITS)


def governed(prefix):
    """True when a negation/deferral directly governs what follows."""
    tail = prefix.rstrip(" \t\"\'`()[]{}:：-–—")
    return bool(GOVERNED_EN.search(tail) or GOVERNED_AR.search(tail))


def clauses(line):
    # Headings and code spans count as claims (fail closed); only an
    # identifier naming this guard is not an assertion.
    t = re.sub(r"\S*merge_claim_guard\S*", " ", line)
    # The fail-closed idiom is not a closure assertion.
    t = re.sub(r"\bfail(?:s|ed|ing)?[- ]closed\b", "fail-shut", t, flags=re.I)
    parts = []
    for c in BOUNDARY.split(t):
        if not c.strip():
            continue
        # A seq-evidence continuation clause (no assertion of its
        # own) attaches to the clause before it.
        if parts and SEQ_WORD.search(norm(c)) and not CLAIM.search(norm(c)):
            parts[-1] += ", " + c
        else:
            parts.append(c)
    return parts


def check(text):
    text = re.sub(r"\b(fail(?:s|ed|ing)?)\s*\n\s*closed\b",
                  r"\1-shut", text, flags=re.I)
    lines = text.splitlines()
    codes = set()
    assertions = 0
    explicit_negation = False
    for i, line in enumerate(lines):
        labelled = ""
        for nxt in lines[i + 1:i + 3]:
            if not nxt.strip():
                continue
            if LABEL.search(nxt):
                labelled = nxt
            break
        parts = clauses(line)
        for j, clause in enumerate(parts):
            c = norm(clause)
            claims = list(CLAIM.finditer(c))
            if not claims:
                topic = TOPIC.search(c)
                if topic and (governed(c[:topic.start()])
                              or POST_TOPIC_NEGATION.search(c[topic.end():])):
                    explicit_negation = True
                continue
            # Each assertion is judged on the segment since the
            # previous one, so a negation governing an earlier
            # assertion does not mask a later one in the same clause,
            # and a negation governing something else in the segment
            # does not mask this assertion either.
            prev_end = 0
            for claim in claims:
                prefix = c[prev_end:claim.start()]
                prev_end = claim.end()
                if governed(prefix) or INSIDE_NEGATION.search(claim.group(0)):
                    explicit_negation = True
                    continue
                assertions += 1
                # The labelled line covers only the last clause.
                scope = c + ("\n" + norm(labelled)
                             if labelled and j == len(parts) - 1 else "")
                seq = SEQ.search(scope)
                if not seq or int(seq.group(1)) <= 0:
                    codes.add("CLAIM_WITHOUT_SEQ_EVIDENCE")
                    if SEQ_WORD.search(scope):
                        codes.add("INVALID_SEQ_EVIDENCE")
    if codes:
        return sorted(codes), 1
    if assertions == 0 and not explicit_negation:
        return ["NO_MERGE_ACCEPTANCE_CLAIM"], 2
    return [], 0


def main(argv):
    if len(argv) != 2:
        print(json.dumps({"codes": ["UNREADABLE_INPUT"]}))
        return 2
    try:
        raw = open(argv[1], "rb").read()
        if not raw.strip():
            raise ValueError("empty")
        text = raw.decode("utf-8")
    except Exception:
        print(json.dumps({"codes": ["UNREADABLE_INPUT"]}))
        return 2
    codes, status = check(text)
    print(json.dumps({"codes": codes}))
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv))
