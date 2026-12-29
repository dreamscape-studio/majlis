#!/usr/bin/env python3
"""I-382 delivery-fields lint (Muse 16).

Read-only check that a delivery report carries explicit, non-empty
``skill``, ``evidence`` and ``NOT TESTED`` fields.

Exit codes: 0 = all three fields present with a value,
1 = at least one field missing or empty,
2 = fail closed (missing/unreadable file, empty file, non-UTF-8).
Python 3 standard library only; the report is never modified.
"""
import argparse
import json
import re
import sys
from pathlib import Path

FIELDS = ("skill", "evidence", "NOT TESTED")

# A field is an explicit labelled line, e.g. "- skill: ...",
# "**evidence:** ..." or "NOT TESTED: ...".  A mere mention of the
# word inside prose does not count.
_PATTERNS = {
    "skill": re.compile(
        r"^\s*(?:[-*+]\s*)?(?:\*\*|__)?skill(?:\*\*|__)?\s*[:：\-]\s*(.*)$",
        re.IGNORECASE),
    "evidence": re.compile(
        r"^\s*(?:[-*+]\s*)?(?:\*\*|__)?evidence(?:\*\*|__)?\s*[:：\-]\s*(.*)$",
        re.IGNORECASE),
    "NOT TESTED": re.compile(
        r"^\s*(?:[-*+]\s*)?(?:\*\*|__)?NOT[ _\-]TESTED(?:\*\*|__)?\s*[:：\-]\s*(.*)$",
        re.IGNORECASE),
}


def _is_field_line(line):
    return any(p.match(line) for p in _PATTERNS.values())


def find_fields(text):
    """Return {field: line_number} for fields with a non-empty value.

    The value may sit on the labelled line itself or, when that line
    ends at the label, on the next non-empty line -- unless that line
    is another field label, which means this field is empty.
    """
    lines = text.splitlines()
    found = {}
    for field, pattern in _PATTERNS.items():
        for i, line in enumerate(lines):
            m = pattern.match(line)
            if not m:
                continue
            value = m.group(1).strip().strip("*_").strip()
            if not value:
                for nxt in lines[i + 1:]:
                    if not nxt.strip():
                        continue
                    if _is_field_line(nxt):
                        break
                    value = nxt.strip()
                    break
            if value:
                found[field] = i + 1
                break
    return found


def check(path):
    """Return (exit_code, payload_dict)."""
    p = Path(path)
    try:
        raw = p.read_bytes()
    except OSError as exc:
        return 2, {"ok": False, "error": f"cannot read {path}: {exc.strerror or exc}"}
    if not raw.strip():
        return 2, {"ok": False, "error": f"empty file: {path}"}
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        return 2, {"ok": False, "error": f"not UTF-8: {path} ({exc})"}
    found = find_fields(text)
    missing = [f for f in FIELDS if f not in found]
    return (0 if not missing else 1), {
        "ok": not missing,
        "file": str(path),
        "present": {f: found[f] for f in FIELDS if f in found},
        "missing": missing,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("report", help="delivery report to check (read-only)")
    ap.add_argument("--format", choices=("text", "json"), default="text")
    ap.add_argument("--json", action="store_true", help="alias for --format json")
    args = ap.parse_args(argv)
    code, payload = check(args.report)
    if args.json or args.format == "json":
        print(json.dumps(payload, ensure_ascii=False, sort_keys=True))
    elif code == 2:
        print(f"ERROR: {payload['error']}", file=sys.stderr)
    elif code == 0:
        where = ", ".join(f"{f} line {payload['present'][f]}" for f in FIELDS)
        print(f"OK: skill, evidence and NOT TESTED present ({where})")
    else:
        for f in payload["missing"]:
            print(f"MISSING_FIELD {f}")
        print(f"FAIL: {len(payload['missing'])} field(s) missing or empty")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
