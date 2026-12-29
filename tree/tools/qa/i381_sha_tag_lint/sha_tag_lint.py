#!/usr/bin/env python3
"""I-381: lint SHA-256 tags in a delivery report.

Every SHA-256 tag value must be exactly 64 hex characters. A
malformed tag fails even when a valid 64-hex hash appears elsewhere
in the report (the non-blocking note from the I-375 review). At
least one valid labelled tag is required; an unlabelled hash alone
does not satisfy the field.

A tag is a ``SHA-256``/``SHA256`` label followed, on the same line
or the next, by a hash-like value token (contains a digit, at
least 6 chars, optional ``:``/``=`` and backticks). Prose mentions
such as "SHA-256 value of exactly 64 hex" are not tags.

Fail closed: exit 0 clean, 1 missing tag, 2 malformed tag or bad
input (unreadable/empty/binary/non-UTF-8). In a batch, 2 dominates
1. One JSON object per file. Read-only, stdlib only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

LABEL = re.compile(
    r"SHA-?256\b[ \t\u200e\u200f]*[:=]?[ \t\u200e\u200f]*`?"
    r"([0-9A-Za-z][0-9A-Za-z_-]*)?", re.IGNORECASE)
HEX64 = re.compile(r"^[0-9a-fA-F]{64}$")


def _hash_like(token):
    if not token or len(token) < 6:
        return False
    # All-hex (a hash may contain no digit) or digit-bearing token.
    return bool(re.fullmatch(r"[0-9a-fA-F]+", token)) or \
        any(c.isdigit() for c in token)


def tag_values(text):
    """Return candidate tag values in order of appearance."""
    values = []
    lines = text.splitlines()
    for i, line in enumerate(lines):
        for m in LABEL.finditer(line):
            token = m.group(1)
            if _hash_like(token):
                values.append(token)
            elif token is None and i + 1 < len(lines):
                # Label alone at line end: value may start the next line.
                nxt = re.match(r"[ \t\u200e\u200f]*`?([0-9A-Za-z][0-9A-Za-z_-]*)",
                               lines[i + 1])
                if nxt and _hash_like(nxt.group(1)):
                    values.append(nxt.group(1))
    return values


def lint_text(text):
    values = tag_values(text)
    malformed = [v for v in values if not HEX64.match(v)]
    if malformed:
        return [], ["MALFORMED_SHA_TAG"]
    if not values:
        return ["MISSING_SHA_TAG"], []
    return [], []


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
    findings, malformed = lint_text(text)
    if malformed:
        return {"file": str(path), "status": "malformed", "codes": malformed}
    if findings:
        return {"file": str(path), "status": "findings", "codes": findings}
    return {"file": str(path), "status": "ok", "codes": []}


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Lint SHA-256 tags: a malformed tag fails even "
                    "beside a valid hash elsewhere.")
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
