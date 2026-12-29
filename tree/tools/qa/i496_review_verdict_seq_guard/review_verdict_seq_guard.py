#!/usr/bin/env python3
"""I-496: guard review-verdict claims that lack a checkable seq reference.

Read-only, standard library only. A report that claims a reviewer
accepted / rejected / returned work, or states a review verdict, must
carry a numeric ``seq N`` reference in the same sentence, so a reader
can open the exact message that carries the verdict. Claims without
one fail closed (exit 1); unreadable input exits 2 without traceback.
Codes only are printed, never the claimed text.
"""
import json
import re
import sys

MISSING = "REVIEW_VERDICT_SEQ_MISSING"
INVALID = "REVIEW_VERDICT_SEQ_INVALID"
UNREADABLE = "INPUT_UNREADABLE"

_DIGITS = "0-9\u0660-\u0669\u06f0-\u06f9"
# A checkable reference: seq 22707 / seq: 22707 / seq=22707 / seq #22707,
# optionally a range seq 22707-22710. Value must be positive.
SEQ_RE = re.compile(
    r"\bseq\s*[:=#]?\s*#?\s*([" + _DIGITS + r"]+)(?:\s*[-–]\s*[" + _DIGITS + r"]+)?",
    re.IGNORECASE,
)
# A seq mention that is not checkable: seq TODO / seq XXX / seq ؟؟ / seq N/A
SEQ_PLACEHOLDER_RE = re.compile(
    r"\bseq\s*[:=#]?\s*#?\s*(?:TODO|TBD|XXX+|N/?A|\?+|؟+|—|-{2,}|\.\.\.)",
    re.IGNORECASE,
)

# Verdict-claim phrases (Arabic studio usage + English). Deliberately
# specific past-tense / verdict forms: pending forms such as
# "بانتظار قبول Leader", "طابور قبول Leader", "لمراجعة Muse 13" and
# "ثم قبول Leader" are queue/assignment statements, not verdict claims,
# and do not match.
CLAIM_PATTERNS = [
    r"مقبول(?:ة|تان)?\s+على\s+الدليل",
    r"مقبول(?:ة)?\s+(?:من|عند|لدى)\s+(?:المراجع|Muse|Leader)",
    r"حكم(?:ا|ي|ه|ها|هم)?\s+(?:المراجعة|مراجعة)",
    r"حكم[^.؛\n]{0,60}?(?:بقبول|بالقبول|بإرجاع|بالإرجاع|بـ?رفض|مقبول|مُرجع|مُرجعة|مرجعة)",
    r"(?:قبول|إرجاع|رفض)\s+(?:المراجع|مراجعة)",
    r"مراجعة[^.؛\n]{0,40}?(?:مقبول|مرفوض|مُرجع|مُرجعة|مرجعة)",
    r"(?:أُرجع|أرجعها|أرجعه|رُفض|رُفضت|قُبل|قُبلت)\s+(?:من|عند|لدى)?\s*(?:المراجع|Muse|Leader)?",
    r"review\s+verdict",
    r"verdict\s*(?:is|was|:)\s*(?:accepted|approved|rejected|returned)",
    r"reviewer\s+(?:accepted|approved|rejected|returned)",
    r"(?:accepted|approved|rejected|returned)\s+by\s+(?:the\s+)?reviewer",
    r"accepted\s+on\s+(?:the\s+)?evidence",
]
CLAIM_RE = re.compile("|".join("(?:%s)" % p for p in CLAIM_PATTERNS), re.IGNORECASE)

# Negated / not-yet statements are not verdict claims.
NEGATION_RE = re.compile(
    r"(?:^|\s)(?:لا|لم|لن|بلا|بدون|غير|ليس|ليست)\s+"
    r"(?:\S+\s+){0,2}?(?:حكم|قبول|مقبول|مراجعة|verdict|accepted|approved)",
    re.IGNORECASE,
)
PENDING_RE = re.compile(
    r"بانتظار\s+(?:حكم|قبول|مراجعة)|طابور\s+قبول|لا\s+حكم\s+قبل|"
    r"no\s+verdict\s+yet|not\s+(?:yet\s+)?(?:accepted|approved|reviewed)",
    re.IGNORECASE,
)


def _to_int(digits):
    table = {}
    for i in range(10):
        table[chr(0x660 + i)] = str(i)
        table[chr(0x6F0 + i)] = str(i)
    return int("".join(table.get(c, c) for c in digits))


def segments(text):
    """Yield sentences; wrapped lines join, bullets/blank lines split."""
    blocks = []
    current = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            if current:
                blocks.append(" ".join(current))
                current = []
            continue
        if re.match(r"^(?:[-*•]|\d+[.)])\s", stripped) and current:
            blocks.append(" ".join(current))
            current = [stripped]
        else:
            current.append(stripped)
    if current:
        blocks.append(" ".join(current))
    for block in blocks:
        for sentence in re.split(r"(?<=[.؛;])\s+", block):
            if sentence.strip():
                yield sentence


def check_text(text):
    codes = []
    for sentence in segments(text):
        if not CLAIM_RE.search(sentence):
            continue
        if PENDING_RE.search(sentence) and not re.search(
            r"مقبول(?:ة)?\s+على\s+الدليل|accepted\s+on\s+(?:the\s+)?evidence",
            sentence, re.IGNORECASE,
        ):
            continue
        if NEGATION_RE.search(sentence):
            continue
        seqs = SEQ_RE.findall(sentence)
        if any(_to_int(s) > 0 for s in seqs):
            continue
        if seqs or SEQ_PLACEHOLDER_RE.search(sentence):
            if INVALID not in codes:
                codes.append(INVALID)
        elif MISSING not in codes:
            codes.append(MISSING)
    return codes


def main(argv):
    if len(argv) < 2:
        print(json.dumps([UNREADABLE]))
        return 2
    codes = []
    for path in argv[1:]:
        try:
            with open(path, "r", encoding="utf-8") as handle:
                text = handle.read()
        except (OSError, UnicodeDecodeError):
            print(json.dumps([UNREADABLE]))
            return 2
        for code in check_text(text):
            if code not in codes:
                codes.append(code)
    print(json.dumps(sorted(codes)))
    return 1 if codes else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
