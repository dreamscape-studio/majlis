#!/usr/bin/env python3
"""I-503: verify pulse/delivery unread-count and last-read-seq claims.

A pulse or delivery report must state, explicitly and checkably:
  * an unread count (Arabic or English), and
  * the last seq read.
It fails closed (exit 1) when either is missing, when a count is
negative or a placeholder, when two counts for the same stage
(before/after reading, or unqualified) disagree, or when the counts
contradict the declared seq values (last-read past the declared last
seq; zero unread after reading while last-read is behind the declared
last seq; positive unread after reading while last-read equals it).
A file with no pulse/delivery marker at all is NO_PULSE_OR_DELIVERY.
Unreadable, missing, empty, or non-UTF-8 input exits 2, no traceback.
Arabic-Indic digits and thousands separators are normalised first, so
a grouped number is read whole, never truncated at the separator.
"""
import re
import sys
from pathlib import Path

DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
NUM = r"(-?\d[\d,٬_]*)"
UNREAD_PATTERNS = [
    re.compile(r"غير\s+المقروء(?:\s+بعد\s+القراءة|\s+قبل\s+القراءة)?\s*[:=]?\s*" + NUM),
    re.compile(r"عدد\s+غير\s+المقروء\s*[:=]?\s*" + NUM),
    re.compile(r"(?i)\bunread(?:\s+count)?\s*[:=]?\s*" + NUM),
]
UNREAD_PLACEHOLDER = re.compile(
    r"(?:غير\s+المقروء|(?i:unread(?:\s+count)?))\s*[:=]\s*(?:TODO|TBD|N/?A|X+|N\b|\?+|غير\s+معروف|unknown)",
    re.I)
# R1: a fractional count/seq is invalid, never truncated to its integer part.
UNREAD_FRACTIONAL = re.compile(
    r"(?:غير\s+المقروء(?:\s+بعد\s+القراءة|\s+قبل\s+القراءة)?|عدد\s+غير\s+المقروء|(?i:unread(?:\s+count)?))\s*[:=]?\s*-?\d+[.٫]\d+")
LAST_READ_FRACTIONAL = re.compile(
    r"(?:قرأت\s+حتى\s+seq|آخر\s+seq\s+مقروء|(?i:last\s*read\s*seq|lastReadSeq|read\s+to\s+seq))\s*[:=]?\s*-?\d+[.٫]\d+", re.I)
LAST_READ_PATTERNS = [
    re.compile(r"قرأت\s+حتى\s+seq\s*[:=]?\s*" + NUM, re.I),
    re.compile(r"آخر\s+seq\s+مقروء\s*[:=]?\s*" + NUM, re.I),
    re.compile(r"(?i)\blast\s*read\s*seq\s*[:=]?\s*" + NUM),
    re.compile(r"(?i)\blastReadSeq\s*[:=]?\s*" + NUM),
    re.compile(r"(?i)\bread\s+to\s+seq\s*[:=]?\s*" + NUM),
]
LAST_SEQ_PATTERNS = [
    re.compile(r"(?i)\blastSeq\s*[:=]?\s*" + NUM),
    re.compile(r"آخر\s+seq\s*(?!مقروء)[:=]?\s*" + NUM, re.I),
]
MARKER = re.compile(r"نبضة|تسليم|(?i:\bpulse\b|\bdelivery\b)")


def parse_num(raw):
    return int(raw.replace(",", "").replace("٬", "").replace("_", ""))


def stage_of(text, start, end):
    # Qualifier inside the match or immediately after the number wins;
    # otherwise a qualifier in the same clause before the claim.
    inside = text[start:end]
    after_seg = re.split(r"[,،;؛.\n]", text[end:end + 30])[0]
    for seg in (inside, after_seg):
        if "بعد القراءة" in seg or re.search(r"(?i)\bafter\b", seg):
            return "after"
        if "قبل القراءة" in seg or re.search(r"(?i)\bbefore\b", seg):
            return "before"
    before_seg = re.split(r"[,،;؛.\n]", text[max(0, start - 40):start])[-1]
    if "بعد القراءة" in before_seg or re.search(r"(?i)\bafter\b", before_seg):
        return "after"
    if "قبل القراءة" in before_seg or re.search(r"(?i)\bbefore\b", before_seg):
        return "before"
    return "plain"


def has_marker(text):
    for m in MARKER.finditer(text):
        before = text[max(0, m.start() - 12):m.start()]
        if re.search(r"(بلا|لا|ليس|without|no)\s*$", before, re.I):
            continue
        return True
    return False


def check(text):
    text = text.translate(DIGITS)
    codes = []
    if not has_marker(text):
        return ["NO_PULSE_OR_DELIVERY"]
    counts = {}  # stage -> set of values
    for pat in UNREAD_PATTERNS:
        for m in pat.finditer(text):
            value = parse_num(m.group(1))
            if value < 0:
                codes.append("NEGATIVE_UNREAD_COUNT")
            counts.setdefault(stage_of(text, m.start(), m.end()), set()).add(value)
    if UNREAD_PLACEHOLDER.search(text) or UNREAD_FRACTIONAL.search(text):
        codes.append("INVALID_UNREAD_COUNT")
    if not counts:
        codes.append("MISSING_UNREAD_COUNT")
    for stage, values in counts.items():
        if len(values) > 1:
            codes.append("CONTRADICTORY_UNREAD_COUNT")
    # R1: every declared last-read value is checked, not just the first;
    # differing values contradict, and zero is not a checkable seq.
    last_read_values = {parse_num(m.group(1)) for pat in LAST_READ_PATTERNS
                        for m in pat.finditer(text)}
    last_read = next(iter(last_read_values)) if len(last_read_values) == 1 else None
    if not last_read_values:
        codes.append("MISSING_LAST_READ_SEQ")
    if len(last_read_values) > 1:
        codes.append("CONTRADICTORY_SEQ")
    if any(v <= 0 for v in last_read_values) or LAST_READ_FRACTIONAL.search(text):
        codes.append("INVALID_LAST_READ_SEQ")
    last_seq_values = {parse_num(m.group(1)) for pat in LAST_SEQ_PATTERNS
                       for m in pat.finditer(text)}
    last_seq = next(iter(last_seq_values)) if len(last_seq_values) == 1 else None
    if len(last_seq_values) > 1:
        codes.append("CONTRADICTORY_SEQ")
    if last_read is not None and last_seq is not None:
        if last_read > last_seq:
            codes.append("CONTRADICTORY_SEQ")
        after = counts.get("after") or counts.get("plain") or set()
        if len(after) == 1:
            value = next(iter(after))
            if value == 0 and last_read < last_seq:
                codes.append("CONTRADICTORY_UNREAD_COUNT")
            if value > 0 and last_read == last_seq:
                codes.append("CONTRADICTORY_UNREAD_COUNT")
    # stable order, no duplicates
    seen, out = set(), []
    for c in codes:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out


def main(argv):
    if not argv:
        print("ERROR: no input files", file=sys.stderr)
        return 2
    failed = False
    for name in argv:
        path = Path(name)
        try:
            raw = path.read_bytes()
        except OSError:
            print(f"{name}: ERROR unreadable", file=sys.stderr)
            return 2
        if not raw.strip():
            print(f"{name}: ERROR empty", file=sys.stderr)
            return 2
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            print(f"{name}: ERROR not utf-8", file=sys.stderr)
            return 2
        codes = check(text)
        if codes:
            failed = True
            for code in codes:
                print(f"{name}: {code}")
        else:
            print(f"{name}: OK")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
