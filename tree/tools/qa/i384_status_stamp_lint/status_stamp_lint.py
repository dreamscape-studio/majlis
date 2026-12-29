#!/usr/bin/env python3
"""I-384: lint a status report for an ISO timestamp and unread count.

The report must carry an ISO-8601 timestamp (date and time, e.g.
2026-12-28T08:31:08.556Z or 2026-12-28 10:35 EET) that is a real
calendar moment, and a labelled unread count (English ``unread`` or
Arabic wording, Arabic-Indic digits accepted).

Fail closed: exit 0 clean, 1 missing/malformed field (named:
MISSING_TIMESTAMP, MALFORMED_TIMESTAMP, MISSING_UNREAD_COUNT,
MALFORMED_UNREAD_COUNT), 2 bad input (unreadable/empty/binary/
non-UTF-8). In a batch, 2 dominates 1. JSON per file, read-only,
stdlib only.
"""
import argparse
import datetime
import json
import re
import sys
from pathlib import Path

# ISO-like candidate: date, separator, time, optional fraction/zone.
ISO_CANDIDATE = re.compile(
    r"\b(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2})"
    r"(?::(\d{2})(?:\.\d+)?)?"
    r"(?:[ \t]*(?:Z|[+-]\d{2}:?\d{2}|[A-Z]{2,5}))?\b")
UNREAD_OK = re.compile(
    r"(?:unread(?:[ \t]+count)?|غير[ \t]+المقروء|غير[ \t]+مقروء|"
    r"عدد[ \t]+غير[ \t]+المقروء)[^\d\n]{0,20}?(\d+)",
    re.IGNORECASE)
UNREAD_LABEL = re.compile(
    r"(?:unread(?:[ \t]+count)?|غير[ \t]+المقروء|غير[ \t]+مقروء|"
    r"عدد[ \t]+غير[ \t]+المقروء)", re.IGNORECASE)
ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def _valid_moment(m):
    year, month, day, hour, minute = (int(m.group(i)) for i in range(1, 6))
    second = int(m.group(6)) if m.group(6) else 0
    try:
        datetime.datetime(year, month, day, hour, minute, second)
    except ValueError:
        return False
    return True


def lint_text(text):
    norm = text.translate(ARABIC_DIGITS)
    codes = []
    candidates = list(ISO_CANDIDATE.finditer(norm))
    if not candidates:
        codes.append("MISSING_TIMESTAMP")
    elif not any(_valid_moment(m) for m in candidates):
        codes.append("MALFORMED_TIMESTAMP")
    negative = re.search(
        r"(?:unread(?:[ \t]+count)?|غير[ \t]+المقروء|غير[ \t]+مقروء)"
        r"[^\d\n]{0,20}?-\d", norm, re.IGNORECASE)
    if negative:
        codes.append("MALFORMED_UNREAD_COUNT")
    elif UNREAD_OK.search(norm):
        pass
    elif UNREAD_LABEL.search(norm):
        codes.append("MALFORMED_UNREAD_COUNT")
    else:
        codes.append("MISSING_UNREAD_COUNT")
    return codes


def lint_file(path):
    p = Path(path)
    try:
        raw = p.read_bytes()
    except OSError:
        return {"file": str(path), "status": "malformed",
                "codes": ["UNREADABLE"]}
    if not raw.strip():
        return {"file": str(path), "status": "malformed",
                "codes": ["EMPTY_FILE"]}
    if b"\x00" in raw:
        return {"file": str(path), "status": "malformed",
                "codes": ["BINARY_FILE"]}
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return {"file": str(path), "status": "malformed",
                "codes": ["NOT_UTF8"]}
    codes = lint_text(text)
    if codes:
        return {"file": str(path), "status": "findings", "codes": codes}
    return {"file": str(path), "status": "ok", "codes": []}


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Lint a status report for ISO timestamp + "
                    "labelled unread count.")
    parser.add_argument("reports", nargs="+", help="report file(s)")
    args = parser.parse_args(argv)
    worst = 0
    for report in args.reports:
        result = lint_file(report)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        if result["status"] == "malformed":
            worst = 2
        elif result["status"] == "findings" and worst == 0:
            worst = 1
    return worst


if __name__ == "__main__":
    sys.exit(main())
