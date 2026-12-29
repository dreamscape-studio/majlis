#!/usr/bin/env python3
"""I-492 percent-claim guard for reports (stdlib, read-only).

Fails closed on percent claims in a report text: a percent over 100
or negative, used + remaining for the same limit not summing to 100,
or two contradictory percent claims for the same limit/role. Arabic
and English role words (used/remaining), Arabic-Indic digits, the
Arabic percent sign and decimal separator are understood; threshold
percents (90%/95% style) are not usage claims. A report with no
percent claim has nothing to guard and is clean. Output is JSON codes
only; input is never echoed. Exit: 0 clean, 1 violations,
2 unreadable/invalid input (dominates, no traceback).
"""
import json
import re
import sys
from pathlib import Path

_DIGITS = {}
for _i in range(10):
    _DIGITS[chr(0x660 + _i)] = str(_i)   # Arabic-Indic
    _DIGITS[chr(0x6F0 + _i)] = str(_i)   # Eastern Arabic-Indic
_DIGITS["٫"] = "."                        # Arabic decimal separator
_DIGITS["−"] = "-"                        # unicode minus
_TRANSLATE = str.maketrans(_DIGITS)

_NUM = r"\d+(?:\.\d+)?"
_PCT = r"(?:%|٪|percent\b|بالمئة|بالمائة|في\s+المئة)"
_CLAIM = re.compile(r"(?P<sign>-)?\s*(?P<num>" + _NUM + r")\s*" + _PCT)
_CLAIM_PREFIX = re.compile(r"[%٪]\s*(?P<sign>-)?\s*(?P<num>" + _NUM + r")")
_NOT_NUMERIC = re.compile(
    r"(?i)\b(?:nan|inf|infinity|tbd|todo|unknown|placeholder)\s*[%٪]"
    r"|\d+\.\d+\.\d+\s*[%٪]")

_ROLES = [
    ("used", re.compile(r"مستخدم|مستعمل|الاستخدام|استخدام|\bused\b|\bconsumed\b", re.I)),
    ("remaining", re.compile(r"متبق|المتبقي|الباقي|باقي|\bremaining\b|\bleft\b", re.I)),
    ("threshold", re.compile(r"عتب|threshold", re.I)),
]
_LIMITS = [
    ("weekly", re.compile(r"أسبوعي|اسبوعي|إسبوعي|\bweekly\b", re.I)),
    ("additional", re.compile(r"إضافي|اضافي|\badditional\b|\bextra\b", re.I)),
    ("daily", re.compile(r"يومي|\bdaily\b", re.I)),
    ("monthly", re.compile(r"شهري|\bmonthly\b", re.I)),
]
_ROLE_BOUNDARY = set(".,،؛;\n")
_LIMIT_BOUNDARY = set(".؛;\n")


def _window(text, start, end, radius, boundaries):
    lo = start
    while lo > 0 and start - lo < radius and text[lo - 1] not in boundaries:
        lo -= 1
    hi = end
    while hi < len(text) and hi - end < radius and text[hi] not in boundaries:
        hi += 1
    return lo, hi


def _nearest(text, start, end, radius, boundaries, patterns,
             exclude_slash=False):
    lo, hi = _window(text, start, end, radius, boundaries)
    best, best_dist = None, None
    for name, pattern in patterns:
        for match in pattern.finditer(text, lo, hi):
            if match.end() <= start:
                if exclude_slash and "/" in text[match.end():start]:
                    continue  # keyword before a slash binds the prior claim
                dist = start - match.end()
            elif match.start() >= end:
                if exclude_slash and "/" in text[end:match.start()]:
                    continue
                dist = match.start() - end
            else:
                dist = 0
            if best_dist is None or dist < best_dist:
                best, best_dist = name, dist
    return best


def _claims(text):
    text = text.translate(_TRANSLATE)
    claims, seen_spans = [], set()
    for pattern in (_CLAIM, _CLAIM_PREFIX):
        for match in pattern.finditer(text):
            span = (match.start("num"), match.end("num"))
            if span in seen_spans:
                continue
            seen_spans.add(span)
            value = float(match.group("num"))
            negative = False
            if match.group("sign"):
                before = text[match.start("sign") - 1] if match.start("sign") else ""
                # A hyphen right after a digit is a range (90-95%), not a sign.
                negative = not (before.isdigit() or before == ".")
            if negative:
                value = -value
            role = _nearest(text, match.start(), match.end(), 30,
                            _ROLE_BOUNDARY, _ROLES, exclude_slash=True)
            limit = _nearest(text, match.start(), match.end(), 70,
                              _LIMIT_BOUNDARY, _LIMITS)
            claims.append({"value": value, "role": role, "limit": limit})
    return claims


def _compatible(a, b):
    return a is None or b is None or a == b


def check_text(text):
    if _NOT_NUMERIC.search(text.translate(_TRANSLATE)):
        codes = {"PERCENT_NOT_NUMERIC"}
    else:
        codes = set()
    claims = _claims(text)
    for claim in claims:
        if claim["value"] > 100:
            codes.add("PERCENT_OVER_100")
        if claim["value"] < 0:
            codes.add("PERCENT_NEGATIVE")
    # An unlabeled restatement of a labeled claim inherits its limit,
    # so it is not compared against other limits (e.g. additional).
    for claim in claims:
        if claim["limit"] is None and claim["role"] is not None:
            for other in claims:
                if (other["limit"] is not None
                        and other["role"] == claim["role"]
                        and abs(other["value"] - claim["value"]) <= 1e-9):
                    claim["limit"] = other["limit"]
                    break
    usable = [c for c in claims if c["role"] != "threshold"]
    for i, first in enumerate(usable):
        for second in usable[i + 1:]:
            same_role = (
                (first["role"] is not None and first["role"] == second["role"])
                or (first["role"] is None and second["role"] is None
                    and first["limit"] is not None
                    and first["limit"] == second["limit"]))
            if (same_role and _compatible(first["limit"], second["limit"])
                    and abs(first["value"] - second["value"]) > 1e-9):
                codes.add("CONTRADICTORY_PERCENT_CLAIMS")
    used = [c for c in usable if c["role"] == "used"]
    remaining = [c for c in usable if c["role"] == "remaining"]
    for u in used:
        for r in remaining:
            if (_compatible(u["limit"], r["limit"])
                    and abs(u["value"] + r["value"] - 100) > 0.01):
                codes.add("USED_REMAINING_SUM_MISMATCH")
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
