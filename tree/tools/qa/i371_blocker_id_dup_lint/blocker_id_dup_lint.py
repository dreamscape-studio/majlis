#!/usr/bin/env python3
"""Lint a blocker register for duplicate or missing blocker ids.

Stdlib only, read-only. Input is a JSON list of blocker objects, or an
object with a "blockers" list. Each blocker should carry a non-empty
string "id"; ids are compared exactly after stripping surrounding
whitespace (case-sensitive). Fails closed: a missing/blank/non-string id
is a violation (MISSING_ID), a repeated id is a violation
(DUPLICATE_ID with all indexes), malformed input exits 2.
Exit 0 = pass, 1 = violations, 2 = bad input. JSON verdict on stdout.
Usage: blocker_id_dup_lint.py <register.json|->
"""
import json
import sys


class BadInput(Exception):
    pass


def parse_register(data):
    if isinstance(data, dict):
        data = data.get("blockers")
    if not isinstance(data, list) or not data:
        raise BadInput("register must be a non-empty list or {blockers: [...]}")
    entries = []
    for i, item in enumerate(data):
        if not isinstance(item, dict):
            raise BadInput(f"entry {i} is not an object")
        entries.append({"index": i, "id": item.get("id")})
    return entries


def check(entries):
    violations = []
    seen = {}
    for e in entries:
        bid = e["id"]
        if not isinstance(bid, str) or not bid.strip():
            violations.append({"code": "MISSING_ID", "index": e["index"]})
            continue
        key = bid.strip()
        seen.setdefault(key, []).append(e["index"])
    for key in sorted(seen):
        if len(seen[key]) > 1:
            violations.append({"code": "DUPLICATE_ID", "id": key,
                               "indexes": seen[key],
                               "count": len(seen[key])})
    return {
        "verdict": "FAIL" if violations else "PASS",
        "blocker_count": len(entries),
        "unique_id_count": len(seen),
        "violations": violations,
    }


def main(argv):
    args = argv[1:]
    if len(args) != 1:
        print(json.dumps({"verdict": "ERROR",
                          "error": "usage: blocker_id_dup_lint.py <register.json|->"}))
        return 2
    try:
        raw = sys.stdin.read() if args[0] == "-" else open(args[0], encoding="utf-8").read()
        result = check(parse_register(json.loads(raw)))
    except (OSError, ValueError, BadInput) as exc:
        print(json.dumps({"verdict": "ERROR", "error": str(exc)}))
        return 2
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0 if result["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
