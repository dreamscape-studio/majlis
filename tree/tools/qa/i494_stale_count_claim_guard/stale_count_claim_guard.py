#!/usr/bin/env python3
"""I-494 stale-count-claim guard for reports (stdlib, read-only).

Fails closed on a count claim in a report text that carries no
measurement source and/or no date: a number presented as a count
(unread/messages/files/tasks/items, Arabic or English, Arabic-Indic
digits understood) must be traceable to where it was measured and
when, otherwise it may be a stale count copied from an old report.
The source and the date may sit in the claim's own line/sentence or
the line/sentence right before it in the same paragraph (a dated
header line covers the claim under it). Task ids (I-494), seq
numbers, dates, times, percents and byte sizes are not count claims.
A report with no count claim is clean. Output is JSON codes only;
input is never echoed. Exit: 0 clean, 1 violations, 2 unreadable
input (dominates, no traceback).
"""
import json
import re
import sys
from pathlib import Path

_DIGITS = {}
for _i in range(10):
    _DIGITS[chr(0x660 + _i)] = str(_i)   # Arabic-Indic
    _DIGITS[chr(0x6F0 + _i)] = str(_i)   # Eastern Arabic-Indic
_TRANSLATE = str.maketrans(_DIGITS)

_NOUN = (r"(?:رسائل|رسالة|ملفات|ملف|مهام|مهمة|عناصر|عنصر|منشنات|منشن|"
         r"غير\s+المقروء|غير\s+مقروءة|"
         r"messages?|files?|tasks?|items?|mentions?|unread)")
_NUM = r"\d+(?:[.,]\d+)?"
# number + count noun, or count noun/label + number
_CLAIM_AFTER = re.compile(r"(?<![\d\-/])" + _NUM + r"\s*" + _NOUN + r"\b", re.I)
_CLAIM_BEFORE = re.compile(
    r"(?:عدد|إجمالي|اجمالي|مجموع|غير\s+المقروء|unread|count|total)"
    r"[^0-9\n]{0,20}?(?<![\d\-/])" + _NUM + r"(?![\d%٪])", re.I)
_NOT_NUMERIC = re.compile(
    r"(?i)(?:عدد|إجمالي|مجموع|غير\s+المقروء|unread|count|total)"
    r"[^0-9\n]{0,20}?\b(?:tbd|todo|unknown|nan|placeholder)\b"
    r"|\b(?:tbd|todo|unknown|nan|placeholder)\s+" + _NOUN + r"\b")

_SOURCE = re.compile(
    r"مصدر|قياس|قِيس|قيس|فحص|وارد|inbox|pachat_inbox|seq|"
    r"عند\s+الفحص|أحصي|احصي|عدّ|عدد\s+مقاس|measured|source|counted|"
    r"knowledge|معرفة\s+المجموعة|قائمة|listing", re.I)
_DATE = re.compile(
    r"\d{4}-\d{2}-\d{2}|\d{1,2}:\d{2}(?::\d{2})?\s*(?:EET|UTC|GMT|صباح|مساء)?"
    r"|\d{4}/\d{2}/\d{2}")


def _segments(text):
    """(start, end) spans of lines/sentences, paragraph-aware."""
    spans = []
    for para in re.finditer(r"[^\n]+(?:\n(?!\n)[^\n]+)*", text):
        base = para.start()
        for seg in re.finditer(r"[^.؛\n]+(?:[.؛]|\n|$)", para.group()):
            if seg.group().strip():
                spans.append((base + seg.start(), base + seg.end(),
                              para.start(), para.end()))
    return spans


def check_text(text):
    text = text.translate(_TRANSLATE)
    codes = set()
    if _NOT_NUMERIC.search(text):
        codes.add("COUNT_NOT_NUMERIC")
    claims = []
    seen = set()
    for pattern in (_CLAIM_AFTER, _CLAIM_BEFORE):
        for match in pattern.finditer(text):
            if match.span() in seen:
                continue
            seen.add(match.span())
            claims.append(match.span())
    if not claims:
        return sorted(codes)
    segments = _segments(text)
    for start, end in claims:
        window = text[start:end]
        for idx, (seg_lo, seg_hi, para_lo, para_hi) in enumerate(segments):
            if seg_lo <= start < seg_hi:
                window = text[seg_lo:seg_hi]
                # A dated/sourced header right before, same paragraph.
                if idx > 0 and segments[idx - 1][2] == para_lo:
                    prev_lo, prev_hi = segments[idx - 1][0], segments[idx - 1][1]
                    prev = text[prev_lo:prev_hi]
                    # Only a header (no count claim of its own) covers.
                    if not (_CLAIM_AFTER.search(prev)
                            or _CLAIM_BEFORE.search(prev)):
                        window = prev + " " + window
                break
        if not _SOURCE.search(window):
            codes.add("COUNT_CLAIM_WITHOUT_SOURCE")
        if not _DATE.search(window):
            codes.add("COUNT_CLAIM_WITHOUT_DATE")
    return sorted(codes)


def check_file(path):
    try:
        text = Path(path).read_bytes().decode("utf-8")
        if not text.strip():
            return 2, ["UNREADABLE_INPUT"]
    except (OSError, UnicodeDecodeError):
        return 2, ["UNREADABLE_INPUT"]
    codes = check_text(text)
    return (1 if codes else 0), codes


def main(argv):
    if len(argv) < 2:
        print(json.dumps({"codes": ["UNREADABLE_INPUT"], "ok": False},
                         sort_keys=True))
        return 2
    worst, all_codes = 0, set()
    for path in argv[1:]:
        code, codes = check_file(path)
        worst = max(worst, code)
        all_codes.update(codes)
    print(json.dumps({"codes": sorted(all_codes), "ok": worst == 0},
                     sort_keys=True))
    return worst


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
