#!/usr/bin/env python3
"""Lint a blocker register: every blocker needs an owner and a review date.

Stdlib only, read-only. Input is a JSON list of blocker objects, or an
object with a "blockers" list. Each blocker: {"id": str, "owner": str,
"review_date": "YYYY-MM-DD"} ("title" optional, carried through).
Fails closed: a missing/blank owner, a missing review date, or a review
date before today are violations; malformed input exits 2.
Exit 0 = pass, 1 = violations, 2 = bad input. JSON verdict on stdout.
Usage: blocker_owner_lint.py <register.json|-> [--today YYYY-MM-DD]
"""
import datetime
import json
import sys


class BadInput(Exception):
    pass


def parse_date(value, what):
    if not isinstance(value, str):
        raise BadInput(f"{what} is not a YYYY-MM-DD string")
    try:
        return datetime.date.fromisoformat(value.strip())
    except ValueError:
        raise BadInput(f"{what} is not a valid YYYY-MM-DD date: {value!r}")


def parse_register(data):
    if isinstance(data, dict):
        data = data.get("blockers")
    if not isinstance(data, list) or not data:
        raise BadInput("register must be a non-empty list or {blockers: [...]}")
    entries = []
    for i, item in enumerate(data):
        if not isinstance(item, dict):
            raise BadInput(f"entry {i} is not an object")
        bid = item.get("id")
        if bid is not None and not isinstance(bid, str):
            raise BadInput(f"entry {i} id is not a string")
        entries.append({
            "index": i,
            "id": bid if bid and bid.strip() else f"entry-{i}",
            "owner": item.get("owner"),
            "review_date": item.get("review_date"),
        })
    return entries


def check(entries, today):
    violations = []
    for e in entries:
        owner = e["owner"]
        if not isinstance(owner, str) or not owner.strip():
            violations.append({"code": "MISSING_OWNER", "id": e["id"]})
        raw = e["review_date"]
        if raw is None or (isinstance(raw, str) and not raw.strip()):
            violations.append({"code": "MISSING_REVIEW_DATE", "id": e["id"]})
            continue
        due = parse_date(raw, f"review_date of {e['id']}")
        if due < today:
            violations.append({"code": "OVERDUE_REVIEW", "id": e["id"],
                               "review_date": due.isoformat(),
                               "today": today.isoformat(),
                               "days_overdue": (today - due).days})
    return {
        "verdict": "FAIL" if violations else "PASS",
        "blocker_count": len(entries),
        "today": today.isoformat(),
        "violations": violations,
    }


def main(argv):
    args = argv[1:]
    today = datetime.date.today()
    if "--today" in args:
        pos = args.index("--today")
        if pos + 1 >= len(args):
            print(json.dumps({"verdict": "ERROR", "error": "--today needs a date"}))
            return 2
        try:
            today = parse_date(args[pos + 1], "--today")
        except BadInput as exc:
            print(json.dumps({"verdict": "ERROR", "error": str(exc)}))
            return 2
        args = args[:pos] + args[pos + 2:]
    if len(args) != 1:
        print(json.dumps({"verdict": "ERROR",
                          "error": "usage: blocker_owner_lint.py <register.json|-> [--today YYYY-MM-DD]"}))
        return 2
    try:
        raw = sys.stdin.read() if args[0] == "-" else open(args[0], encoding="utf-8").read()
        result = check(parse_register(json.loads(raw)), today)
    except (OSError, ValueError, BadInput) as exc:
        print(json.dumps({"verdict": "ERROR", "error": str(exc)}))
        return 2
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0 if result["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
