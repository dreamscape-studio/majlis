#!/usr/bin/env python3
"""Guard: a delivery must name an executor and a different reviewer.

Recognised declarations (English/Arabic, case-insensitive), for example:

    Executor: Muse 19; Reviewer: Muse 18
    implemented by Muse 19, reviewed by Muse 18
    المنفذ: Muse 19؛ المراجع: Muse 18
    Muse 19 (executor); Muse 18 (reviewer)

Exit codes (fail closed, never a traceback):
    0  clean: at least one named executor and one named reviewer, and
       no name appears in both roles
    1  planted violation: MISSING_EXECUTOR, MISSING_REVIEWER, or
       SAME_PERSON_REVIEWER_EXECUTOR
    2  unreadable input: missing / empty / non-UTF-8 / wrong usage

Placeholder values (TBD, ?, unknown, none, غير محدد, ...) name nobody.
Agent numbers are normalised across digit scripts and leading zeros
("Muse ١٩" and "Muse 019" are both Muse 19), and a negated
declaration ("Not executor: Muse 19", "ليس المنفذ: Muse 19") names
nobody in that role. The guard checks the declarations in the text;
it does not prove that the named reviewer actually reviewed anything.
"""
import re
import sys

EXECUTOR_LABEL = (
    r"(?:executor|implementer|implemented\s+by|executed\s+by|"
    r"execution\s+by|المنف[ّ]?ذ|منف[ّ]?ذ|نف[ّ]?ذ(?:ها|ه)?|تنفيذ)"
)
REVIEWER_LABEL = (
    r"(?:non[-\s]?executor\s+reviewer|reviewer|reviewed\s+by|"
    r"review\s+by|المراجع(?:\s+غير\s+المنف[ّ]?ذ)?|مراجعة|مراجع|"
    r"يراجع(?:ها|ه)?|تراجع(?:ها|ه)?)"
)
# A label only counts as a declaration when a value follows it directly
# (optional "is"/هو/هي and punctuation), so prose such as "after review"
# or "بعد تنفيذ المهمة" does not invent a role holder.
DECLARATION_RE = {
    "executor": re.compile(
        r"(?<![A-Za-z0-9_\u0600-\u06FF])(?<!non[-\s])(?<!غير\s)" +
        EXECUTOR_LABEL +
        r"(?![A-Za-z0-9_\u0600-\u06FF])\s*(?:is|was|هو|هي)?\s*"
        r"[:=：\-–—]?\s*"
        r"([^;\n.،؛]*)",
        re.IGNORECASE),
    "reviewer": re.compile(
        r"(?<![A-Za-z0-9_\u0600-\u06FF])" + REVIEWER_LABEL +
        r"(?![A-Za-z0-9_\u0600-\u06FF])\s*(?:is|was|هو|هي)?\s*"
        r"[:=：\-–—]?\s*"
        r"([^;\n.،؛]*)",
        re.IGNORECASE),
}
# "Muse 19 (executor)", "Muse 18 is the reviewer", "Muse 19 منفذًا".
REVERSE_RE = {
    "executor": re.compile(
        r"(Muse\s*\d+|Leader|DreamScape|@[A-Za-z][\w.-]*)"
        r"\s*(?:\(|,)?\s*(?:is\s+(?:the\s+)?)?"
        r"(?:executor|implementer|المنف[ّ]?ذ|منف[ّ]?ذًا?)\b",
        re.IGNORECASE),
    "reviewer": re.compile(
        r"(Muse\s*\d+|Leader|DreamScape|@[A-Za-z][\w.-]*)"
        r"\s*(?:\(|,)?\s*(?:is\s+(?:the\s+)?)?"
        r"(?:non[-\s]?executor\s+)?"
        r"(?:reviewer|المراجع|مراجعًا?)\b",
        re.IGNORECASE),
}
NEXT_LABEL_RE = re.compile(
    r"\b(?:" + EXECUTOR_LABEL + r"|" + REVIEWER_LABEL + r")\b",
    re.IGNORECASE)
PLACEHOLDERS = {
    "", "tbd", "?", "؟", "...", "…", "x", "xx", "n/a", "na", "none",
    "unknown", "unnamed", "someone", "somebody", "anyone", "else",
    "غير محدد", "غير مسمى", "لا أحد", "لا يوجد", "مجهول", "-",
}
LEADING_NOISE = re.compile(
    r"^(?:is|was|by|the|a|an|هو|هي|عند|من|كغير\s+منف[ّ]?ذ|"
    r"غير\s+المنف[ّ]?ذ|non[-\s]?executor)\b\s*[:=：\-–—]?\s*",
    re.IGNORECASE)
ARABIC_STOP = {
    "غير", "المنفذ", "المراجع", "عند", "هو", "هي", "بعد", "قبل", "ثم",
    "في", "من", "إلى", "على", "أن", "لا", "لم", "لن", "ما", "هذا", "هذه",
}
LATIN_STOP = {
    "the", "a", "an", "delivery", "review", "executor", "reviewer",
    "task", "gate", "next", "owner", "leader acceptance",
}


_DIGITS = str.maketrans(
    "٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")


def _normalise(name):
    name = name.strip().strip("@`\"'()[]{}<>.,:;،؛")
    name = name.translate(_DIGITS)
    name = re.sub(r"\s+", " ", name)
    return name.lower().replace(" ", "")


# A negation governing the label itself ("Not executor: ...",
# "isn't the reviewer: ...", "ليس المنفذ: ...") declares nobody.
# The look-back stops at the last clause delimiter, so a negation in
# an earlier clause does not cancel a later real declaration.
_NEGATED_LABEL_RE = re.compile(
    r"(?:\bnot|\bn['’]t|\bnever|\bno\s+longer|"
    r"ليس|ليست|لم\s+يكن|لم\s+تكن|غير)"
    r"\s+(?:the\s+|a\s+|an\s+)?$",
    re.IGNORECASE)


def _is_negated(text, label_start):
    before = text[max(0, label_start - 60):label_start]
    before = re.split(r"[;\n.،؛]", before)[-1]
    return bool(_NEGATED_LABEL_RE.search(before))


def _extract_name(segment):
    """Return the name a declaration segment starts with, or None."""
    text = segment.strip().strip("-•*`\"' ")
    # Bound the value at the next role label on the same segment.
    nxt = NEXT_LABEL_RE.search(text)
    if nxt:
        text = text[:nxt.start()].strip(" ,،؛:-–—")
    for _ in range(3):
        stripped = LEADING_NOISE.sub("", text, count=1)
        if stripped == text:
            break
        text = stripped.strip()
    if not text or text.lower().rstrip(".") in PLACEHOLDERS:
        return None
    first = re.split(r"[\s,،؛()\[\]]+", text, maxsplit=1)[0]
    if first.lower().rstrip(".") in PLACEHOLDERS:
        return None

    m = re.match(r"Muse\s*(\d+)\b", text, re.IGNORECASE)
    if m:
        # "Muse ١٩", "Muse ۰۱۹" and "Muse 019" are all Muse 19.
        return "Muse " + str(int(m.group(1).translate(_DIGITS)))
    m = re.match(r"(Leader|DreamScape)\b", text, re.IGNORECASE)
    if m:
        return m.group(1)
    m = re.match(r"@([A-Za-z][\w.-]*)", text)
    if m:
        return m.group(1)
    m = re.match(r"`([^`]{2,60})`", text)
    if m and m.group(1).strip().lower() not in PLACEHOLDERS:
        return m.group(1).strip()
    # Capitalised personal name, one to three words.
    m = re.match(
        r"([A-Z][a-z'’]+(?:-[A-Z][a-z'’]+)?"
        r"(?:\s+[A-Z][a-z'’]+(?:-[A-Z][a-z'’]+)?){0,2})", text)
    if m and m.group(1).lower() not in LATIN_STOP:
        return m.group(1)
    # Arabic personal name, one to three words, stopwords excluded.
    words = re.findall(r"[\u0600-\u06FF]+", text)
    name_words = []
    for word in words[:3]:
        if word in ARABIC_STOP:
            break
        name_words.append(word)
    if name_words and " ".join(name_words) not in PLACEHOLDERS:
        return " ".join(name_words)
    return None


def _role_names(text, role):
    names = []
    for m in DECLARATION_RE[role].finditer(text):
        if _is_negated(text, m.start()):
            continue
        name = _extract_name(m.group(1))
        if name:
            names.append(name)
    for m in REVERSE_RE[role].finditer(text):
        name = _extract_name(m.group(1))
        if name:
            names.append(name)
    return names


def check(text):
    """Return list of (code, detail) findings; empty means clean."""
    executors = _role_names(text, "executor")
    reviewers = _role_names(text, "reviewer")
    findings = []
    if not executors:
        findings.append((
            "MISSING_EXECUTOR",
            "delivery names no executor (placeholder names nobody)"))
    if not reviewers:
        findings.append((
            "MISSING_REVIEWER",
            "delivery names no reviewer (placeholder names nobody)"))
    reviewer_keys = {_normalise(n): n for n in reviewers}
    for name in executors:
        key = _normalise(name)
        if key in reviewer_keys:
            findings.append((
                "SAME_PERSON_REVIEWER_EXECUTOR",
                "%s is named as both executor and reviewer" % name))
            break
    return findings


def main(argv):
    if len(argv) != 2:
        print("ERROR exit=2 usage: reviewer_executor_guard.py "
              "<delivery-text-file>")
        return 2
    path = argv[1]
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError as exc:
        print("ERROR exit=2 unreadable: %s (%s)"
              % (path, exc.strerror or exc))
        return 2
    if not raw.strip():
        print("ERROR exit=2 empty file: %s" % path)
        return 2
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        print("ERROR exit=2 not valid UTF-8: %s" % path)
        return 2

    findings = check(text)
    if findings:
        for code, detail in findings:
            print("FAIL %s %s" % (code, detail))
        print("FAIL exit=1 findings=%d" % len(findings))
        return 1
    print("PASS exit=0 executor and reviewer named and different")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except Exception as exc:  # fail closed, no traceback
        print("ERROR exit=2 internal: %s" % type(exc).__name__)
        sys.exit(2)
