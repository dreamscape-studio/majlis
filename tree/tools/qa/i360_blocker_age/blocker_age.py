#!/usr/bin/env python3
"""Report blocker age in days from a JSON list with first-seen dates.

Stdlib only. Exit 0: no open blocker over threshold and none future-dated.
Exit 1: at least one open blocker over threshold or future-dated.
Exit 2: invalid input or arguments (fail-closed).
"""
import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ALLOWED_FIELDS = {"id", "title", "first_seen", "owner", "status"}
OPEN_STATUSES = {"open", "blocked"}
CLOSED_STATUSES = {"resolved", "closed"}


class InputError(Exception):
    pass


def parse_date(value, field):
    if not isinstance(value, str) or not DATE_RE.match(value):
        raise InputError(f"{field} must be a YYYY-MM-DD date string")
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise InputError(f"{field} is not a real calendar date: {value}")


def no_duplicate_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise InputError(f"duplicate JSON key: {key}")
        obj[key] = value
    return obj


def load_blockers(path):
    try:
        raw = Path(path).read_bytes()
    except OSError as exc:
        raise InputError(f"cannot read {path}: {exc.strerror or exc}")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise InputError(f"{path} is not valid UTF-8")
    try:
        data = json.loads(text, object_pairs_hook=no_duplicate_keys)
    except InputError:
        raise
    except json.JSONDecodeError as exc:
        raise InputError(f"{path} is not valid JSON: {exc.msg}")
    if not isinstance(data, list):
        raise InputError("top level must be a JSON list of blockers")
    seen = set()
    blockers = []
    for i, item in enumerate(data):
        where = f"blockers[{i}]"
        if not isinstance(item, dict):
            raise InputError(f"{where} must be an object")
        unknown = sorted(set(item) - ALLOWED_FIELDS)
        if unknown:
            raise InputError(f"{where} has unknown fields: {', '.join(unknown)}")
        bid = item.get("id")
        if not isinstance(bid, str) or not bid.strip():
            raise InputError(f"{where}.id must be a non-empty string")
        if bid in seen:
            raise InputError(f"duplicate blocker id: {bid}")
        seen.add(bid)
        if "first_seen" not in item:
            raise InputError(f"{where}.first_seen is required")
        first_seen = parse_date(item["first_seen"], f"{where}.first_seen")
        for opt in ("title", "owner"):
            if opt in item and not isinstance(item[opt], str):
                raise InputError(f"{where}.{opt} must be a string")
        status = item.get("status", "open")
        if status not in OPEN_STATUSES | CLOSED_STATUSES:
            raise InputError(
                f"{where}.status must be one of open/blocked/resolved/closed")
        blockers.append({
            "id": bid,
            "title": item.get("title", ""),
            "owner": item.get("owner", ""),
            "status": status,
            "first_seen": first_seen,
        })
    return blockers


def build_report(blockers, today, threshold_days):
    rows = []
    closed = 0
    for b in blockers:
        if b["status"] in CLOSED_STATUSES:
            closed += 1
            continue
        age = (today - b["first_seen"]).days
        rows.append({
            "id": b["id"],
            "title": b["title"],
            "owner": b["owner"],
            "status": b["status"],
            "first_seen": b["first_seen"].isoformat(),
            "age_days": age,
            "over_threshold": age > threshold_days,
            "future_dated": age < 0,
        })
    rows.sort(key=lambda r: (-r["age_days"], r["id"]))
    over = [r["id"] for r in rows if r["over_threshold"]]
    future = [r["id"] for r in rows if r["future_dated"]]
    return {
        "ok": not over and not future,
        "today": today.isoformat(),
        "threshold_days": threshold_days,
        "open_count": len(rows),
        "closed_count": closed,
        "over_threshold": over,
        "future_dated": future,
        "blockers": rows,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Report blocker age in days; flag open blockers "
                    "older than the threshold.")
    parser.add_argument("input", help="JSON list of blockers")
    parser.add_argument("--today", default=None,
                        help="reference date YYYY-MM-DD (default: today)")
    parser.add_argument("--threshold-days", type=int, default=7,
                        help="flag open blockers with age_days above this "
                             "(default: 7)")
    args = parser.parse_args(argv)
    try:
        if args.threshold_days < 0:
            raise InputError("--threshold-days must be >= 0")
        today = (parse_date(args.today, "--today") if args.today
                 else date.today())
        blockers = load_blockers(args.input)
    except InputError as exc:
        print(json.dumps({"ok": False, "error": str(exc)},
                         ensure_ascii=False, sort_keys=True))
        return 2
    report = build_report(blockers, today, args.threshold_days)
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
