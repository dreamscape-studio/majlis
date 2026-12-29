#!/usr/bin/env python3
"""Lint a studio delivery report for required evidence fields.

Checks, per report file:
  * an explicit ``NOT TESTED`` statement with content after it,
  * a SHA-256 value of exactly 64 hex characters,
  * non-empty ``skill:`` and ``evidence:`` fields,
  * an explicit unread count (English ``unread`` or Arabic wording).

Exit codes (fail closed): 0 = all present, 1 = findings (missing/empty
fields), 2 = malformed input (unreadable, empty, binary/non-UTF-8, a
SHA-256 label whose value is not 64 hex, or an unread label whose value
is not a non-negative integer).  In a batch, 2 dominates 1.
Output is one JSON object per file on stdout.  Read-only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

HEX64 = re.compile(r"\b[0-9a-fA-F]{64}\b")
# A SHA-256 label followed (within the same line) by a value token.
SHA_LABEL = re.compile(r"SHA-?256\s*[:=]?\s*`?([0-9A-Za-z]+)", re.IGNORECASE)
NOT_TESTED = re.compile(r"NOT TESTED\b\s*[:\-]?\s*(\S.*)?$")
FIELD = {
    "skill": re.compile(r"(?im)^[ \t]*(?:[-*][ \t]*)?skill[ \t]*:[ \t]*(.*)$"),
    "evidence": re.compile(r"(?im)^[ \t]*(?:[-*][ \t]*)?evidence[ \t]*:[ \t]*(.*)$"),
}
# Unread count: label then a number, in English or Arabic.  Arabic digits
# are normalised before matching.  A label with a non-numeric value is
# malformed rather than merely missing.
UNREAD_OK = re.compile(
    r"(?:unread(?:[ \t]+count)?|غير[ \t]+المقروء|غير[ \t]+مقروء|عدد[ \t]+غير[ \t]+المقروء)"
    r"[^\d\n]{0,20}?(\d+)",
    re.IGNORECASE,
)
UNREAD_LABEL = re.compile(
    r"(?:unread(?:[ \t]+count)?|غير[ \t]+المقروء|غير[ \t]+مقروء|عدد[ \t]+غير[ \t]+المقروء)",
    re.IGNORECASE,
)
ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def lint_text(text):
    """Return (findings, malformed) lists of codes for one report text."""
    findings, malformed = [], []
    norm = text.translate(ARABIC_DIGITS)

    nt_lines = [m for m in (NOT_TESTED.search(l) for l in norm.splitlines()) if m]
    if not nt_lines:
        findings.append("MISSING_NOT_TESTED")
    elif not any((m.group(1) or "").strip() for m in nt_lines):
        findings.append("EMPTY_NOT_TESTED")

    if not HEX64.search(norm):
        # A labelled but wrong-length / non-hex value is malformed input,
        # not just an absent field: fail closed.
        labelled = [m.group(1) for m in SHA_LABEL.finditer(norm)]
        bad = [v for v in labelled if not re.fullmatch(r"[0-9a-fA-F]{64}", v)]
        if bad:
            malformed.append("MALFORMED_SHA256")
        else:
            findings.append("MISSING_SHA256")

    for name, pattern in FIELD.items():
        m = pattern.search(norm)
        if not m:
            findings.append(f"MISSING_{name.upper()}")
        elif not m.group(1).strip():
            findings.append(f"EMPTY_{name.upper()}")

    negative = re.search(
        r"(?:unread(?:[ \t]+count)?|غير[ \t]+المقروء|غير[ \t]+مقروء)"
        r"[^\d\n]{0,20}?-\d", norm, re.IGNORECASE)
    if negative:
        malformed.append("MALFORMED_UNREAD_COUNT")
    elif UNREAD_OK.search(norm):
        pass
    elif UNREAD_LABEL.search(norm):
        # Label present but no non-negative integer follows it on the line.
        malformed.append("MALFORMED_UNREAD_COUNT")
    else:
        findings.append("MISSING_UNREAD_COUNT")

    return findings, malformed


def lint_file(path):
    p = Path(path)
    try:
        raw = p.read_bytes()
    except OSError:
        return {"file": str(path), "status": "malformed", "codes": ["UNREADABLE"]}
    if not raw.strip():
        return {"file": str(path), "status": "malformed", "codes": ["EMPTY_FILE"]}
    if b"\x00" in raw:
        return {"file": str(path), "status": "malformed", "codes": ["BINARY_FILE"]}
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return {"file": str(path), "status": "malformed", "codes": ["NOT_UTF8"]}
    findings, malformed = lint_text(text)
    if malformed:
        return {"file": str(path), "status": "malformed", "codes": malformed + findings}
    if findings:
        return {"file": str(path), "status": "findings", "codes": findings}
    return {"file": str(path), "status": "ok", "codes": []}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("reports", nargs="+", help="delivery report file(s) to lint")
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
