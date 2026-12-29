#!/usr/bin/env python3
"""I-400: read-only consistency lint for pulse-count JSON (Muse 16).

Input is a JSON object carrying four counts:
  unread, mentions, replies, fromOwner
Aliases mentionsYou, repliesToYou and fromYourOwner are accepted for
the last three. Extra fields are ignored. Every count must be a
non-negative integer (booleans, floats and numeric strings are not
integers here), and mentions and replies must not exceed unread.

Exit 0: consistent. Exit 1: a violation, reported by code and field
name only (MISSING_FIELD, NON_INTEGER_COUNT, NEGATIVE_COUNT,
MENTIONS_EXCEED_UNREAD, REPLIES_EXCEED_UNREAD, NOT_AN_OBJECT,
DUPLICATE_KEY); input values are never echoed. Exit 2 (fail closed):
missing/unreadable file, empty file, non-UTF-8 content, or invalid
JSON. With several files, exit 2 dominates exit 1.
"""
import argparse
import json
import sys
from pathlib import Path

FIELDS = {
    "unread": ("unread",),
    "mentions": ("mentions", "mentionsYou"),
    "replies": ("replies", "repliesToYou"),
    "fromOwner": ("fromOwner", "fromYourOwner"),
}


def lint_obj(obj):
    """Return list of (code, field-or-None) problems for a parsed value."""
    if not isinstance(obj, dict):
        return [("NOT_AN_OBJECT", None)]
    problems = []
    values = {}
    for field, names in FIELDS.items():
        present = [n for n in names if n in obj]
        if not present:
            problems.append(("MISSING_FIELD", field))
            continue
        value = obj[present[0]]
        if any(obj[n] != value or type(obj[n]) is not type(value)
               for n in present[1:]):
            problems.append(("DUPLICATE_KEY", field))
            continue
        if isinstance(value, bool) or not isinstance(value, int):
            problems.append(("NON_INTEGER_COUNT", field))
            continue
        if value < 0:
            problems.append(("NEGATIVE_COUNT", field))
            continue
        values[field] = value
    if "unread" in values:
        if values.get("mentions", 0) > values["unread"]:
            problems.append(("MENTIONS_EXCEED_UNREAD", "mentions"))
        if values.get("replies", 0) > values["unread"]:
            problems.append(("REPLIES_EXCEED_UNREAD", "replies"))
    return problems


def _no_duplicates(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate key")
        obj[key] = value
    return obj


def lint_file(path):
    """Return (exit_code, problems, error)."""
    try:
        data = Path(path).read_bytes()
    except OSError as exc:
        return 2, [], f"cannot read file: {exc.strerror or exc}"
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return 2, [], "not valid UTF-8"
    if not text.strip():
        return 2, [], "empty file"
    try:
        obj = json.loads(text, object_pairs_hook=_no_duplicates)
    except ValueError as exc:
        if str(exc) == "duplicate key":
            return 1, [("DUPLICATE_KEY", None)], None
        return 2, [], "invalid JSON"
    problems = lint_obj(obj)
    return (1 if problems else 0), problems, None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="+")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--json", action="store_true", help="same as --format json")
    args = parser.parse_args(argv)
    results = []
    worst = 0
    for name in args.files:
        code, problems, error = lint_file(name)
        results.append({"file": name, "ok": code == 0,
                        "problems": [{"code": c, "field": f} for c, f in problems],
                        "error": error})
        worst = max(worst, code)
    if args.json or args.format == "json":
        print(json.dumps({"ok": worst == 0, "files": results}, ensure_ascii=False))
    else:
        for r in results:
            if r["error"]:
                print(f"ERROR: {r['error']}: {r['file']}")
            elif r["problems"]:
                for p in r["problems"]:
                    suffix = f" {p['field']}" if p["field"] else ""
                    print(f"{p['code']}{suffix}: {r['file']}")
            else:
                print(f"OK: pulse counts consistent: {r['file']}")
    return worst


if __name__ == "__main__":
    sys.exit(main())
