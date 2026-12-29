#!/usr/bin/env python3
"""I-499: token/usage claim guard for delivery reports (fail closed).

A report that claims a usage percentage, a remaining-token count, or a
reset/renewal limit must carry dated evidence of an actual usage check
(a usage check/search/lookup phrase plus a calendar-valid ISO date) on
the claim line, or on the immediately following labelled line
(evidence:/usage check:/فحص الاستخدام: ...). R1: the evidence phrase
and its date must sit in one non-negated clause (a negated check such
as "no usage check was done" is not evidence), the evidence date must
not be in the future, and a numeric claim in a heading or code span
counts as a claim (fail closed). A numeric claim is never masked by
NOT TESTED/BLOCKED/not-known words elsewhere on its line.
With no numeric claim, an explicit NOT KNOWN / غير معروف declaration
about usage passes (USAGE_NOT_KNOWN_DECLARED), and a report that never
mentions usage passes too (NO_USAGE_CLAIM): the guard polices
unsupported claims, it does not force a usage figure.
Exit 0 supported/declared/absent, 1 violation, 2 usage/unreadable
input (including empty and invalid UTF-8, no traceback).
"""
import datetime, re, sys
from pathlib import Path

ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
USAGE_WORD = re.compile(
    r"usage|used|remaining|tokens?|quota|limit|reset|renew\w*"
    r"|استخدام|مستهلك|المتبقي|متبقٍ|(?<!\w)حد(?!\w)|تجديد|يُجد|يجدد|رصيد", re.I)
PERCENT = re.compile(r"\d+(?:\.\d+)?\s*(?:%|٪|percent|بالمئة|بالمائة)", re.I)
TOKEN_COUNT = re.compile(
    r"(?:remaining|left|المتبقي|متبقٍ)[^\n]{0,30}?\d[\d,]*"
    # R1: a count, not an identifier/title ("I-499 token-claim",
    # "python3 token_claim_guard.py" are names, not figures).
    r"|\d[\d,]*\s+(?:tokens?|توكن)(?![\w-])", re.I)
RESET_CLAIM = re.compile(
    r"(?:reset|renew\w*|تجديد|يُجدَّد|يجدد|يتجدد)[^\n]{0,40}?"
    r"(?:\d{4}-\d{2}-\d{2}|\d{1,2}:\d{2}|\d+\s*(?:%|٪|hours?|days?|ساعة|يوم))"
    r"|(?:limit|quota|الحد)[^\n]{0,30}?\d[\d,]*", re.I)
NOT_KNOWN = re.compile(r"NOT\s+KNOWN|غير\s+معروف|لا\s+أعرف|مجهول", re.I)
EVIDENCE_PHRASE = re.compile(
    r"usage\s+(?:check|search|lookup|query|measured|reading)"
    r"|checked\s+(?:the\s+)?usage|measured\s+usage"
    r"|(?:فحص|بحث|قياس|تحقق)\s+(?:ال)?استخدام|قياس\s+موثوق", re.I)
ISO_DATE = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")
LABEL = re.compile(
    r"^\s*[-*]?\s*(evidence|usage\s+check|source|الدليل|فحص\s+الاستخدام|المصدر)\s*[:：]",
    re.I)

def norm(s):
    return s.translate(ARABIC_DIGITS)

def claim_text(line):
    # R1 fail closed: headings and code spans can carry a real claim, so
    # nothing is stripped before claim detection.
    return line

NEG_BEFORE = re.compile(
    r"\b(?:no|not|never|without|none)\b"
    r"|(?<!\w)(?:لم|لن|لا|بلا|دون|غير)(?!\w)", re.I)
NEG_AFTER = re.compile(
    r"\b(?:was|were|is|are|has|have|had)?\s*not\s+"
    r"(?:done|performed|made|carried\s+out|checked)\b"
    r"|لم\s+يتم|لم\s+يُجر|غير\s+منجز", re.I)
CLAUSE_SPLIT = re.compile(r"[;\n؛]|\.\s")

def is_claim(line):
    t = norm(claim_text(line))
    if PERCENT.search(t) and USAGE_WORD.search(t):
        return True
    if TOKEN_COUNT.search(t) and USAGE_WORD.search(t):
        return True
    return bool(RESET_CLAIM.search(t))

def evidence_state(scope):
    """ok / invalid_date / future_date / missing, for the claim scope.

    R1: only a clause that itself carries the evidence phrase plus its
    date counts, and a negation governing that phrase (before it, or a
    "not done" after it) voids the clause. The date must be a real
    calendar date and not after today.
    """
    today = datetime.date.today()
    saw_invalid = saw_future = False
    for clause in CLAUSE_SPLIT.split(norm(scope)):
        m = EVIDENCE_PHRASE.search(clause)
        if not m:
            continue
        if NEG_BEFORE.search(clause[:m.start()]):
            continue
        if NEG_AFTER.search(clause[m.end():]):
            continue
        for y, mo, d in ISO_DATE.findall(clause):
            try:
                when = datetime.date(int(y), int(mo), int(d))
            except ValueError:
                saw_invalid = True
                continue
            if when > today:
                saw_future = True
                continue
            return "ok"
    if saw_future:
        return "future_date"
    if saw_invalid:
        return "invalid_date"
    return "missing"

def check(text):
    lines = text.splitlines()
    claims = 0
    declared_not_known = False
    mentions_usage = False
    for i, line in enumerate(lines):
        t = norm(claim_text(line))
        if USAGE_WORD.search(t):
            mentions_usage = True
            if NOT_KNOWN.search(t) and not is_claim(line):
                declared_not_known = True
        if not is_claim(line):
            continue
        claims += 1
        scope = line
        for nxt in lines[i + 1:i + 3]:
            if not nxt.strip():
                continue
            if LABEL.search(norm(nxt)):
                scope = line + "\n" + nxt
            break
        state = evidence_state(scope)
        if state == "missing":
            return 1, (f"FAIL USAGE_CLAIM_WITHOUT_DATED_EVIDENCE: line {i + 1} "
                       "claims usage/reset with no dated usage-check evidence")
        if state == "invalid_date":
            return 1, (f"FAIL INVALID_EVIDENCE_DATE: line {i + 1} "
                       "usage-check evidence date is not a real calendar date")
        if state == "future_date":
            return 1, (f"FAIL FUTURE_EVIDENCE_DATE: line {i + 1} "
                       "usage-check evidence date is in the future")
    if claims:
        return 0, "OK USAGE_CLAIM_WITH_DATED_EVIDENCE"
    if declared_not_known:
        return 0, "OK USAGE_NOT_KNOWN_DECLARED"
    if mentions_usage:
        return 1, ("FAIL USAGE_WITHOUT_EVIDENCE_OR_NOT_KNOWN: usage/reset is "
                   "mentioned with neither dated evidence nor NOT KNOWN")
    return 0, "OK NO_USAGE_CLAIM"

def main(argv):
    if len(argv) > 2 or (len(argv) == 2 and argv[1] in ("-h", "--help")):
        print("usage: token_claim_guard.py [REPORT.md]")
        return 0 if len(argv) == 2 else 2
    path = Path(argv[1]) if len(argv) == 2 else Path("REPORT.md")
    try:
        raw = path.read_bytes()
        if not raw.strip():
            raise ValueError("empty")
        text = raw.decode("utf-8")
    except (OSError, UnicodeDecodeError, ValueError) as e:
        print(f"ERROR UNREADABLE: {path}: {getattr(e, 'strerror', None) or e}")
        return 2
    code, msg = check(text)
    print(msg)
    return code

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
