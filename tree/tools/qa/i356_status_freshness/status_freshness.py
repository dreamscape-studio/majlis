#!/usr/bin/env python3
"""Detect stale or missing status stamps in a JSON file list. Stdlib only.

Input: a JSON list, or a dict holding it under files/items/statuses/records.
Each entry is a dict with a name (name/file/path) and either a stamp field
(stamp/updatedAt/updated_at/addedAt/modified/lastUpdate) or a text/content
field whose first date-like stamp is used. Stamps may be ISO-8601
(2026-12-28T06:56:50Z, with offset), "2026-12-28 08:56 EET" style, or a
bare date. Naive stamps are read as UTC.
Output: one JSON report. Exit 0 = all fresh, 1 = findings
(stale/missing/bad/future/duplicate), 2 = bad input (fail-closed,
including an empty list so a wrong/empty inventory never passes silently).
"""
import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone

LIST_KEYS = ("files", "items", "statuses", "records")
NAME_KEYS = ("name", "file", "path")
STAMP_KEYS = ("stamp", "updatedAt", "updated_at", "addedAt", "modified", "lastUpdate")
TEXT_KEYS = ("text", "content")
TZ_OFFSETS = {"UTC": 0, "GMT": 0, "EET": 2, "EEST": 3, "EST": -5, "EDT": -4,
              "CST": -6, "CDT": -5, "MST": -7, "MDT": -6, "PST": -8, "PDT": -7,
              "CET": 1, "CEST": 2, "IST": 5.5}
STAMP_RE = re.compile(
    r"\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?"
    r"(?:Z|[+-]\d{2}:?\d{2}| [A-Z]{2,5})?)?")


class BadInput(Exception):
    pass


def parse_stamp(value):
    """Return an aware datetime, or raise BadInput."""
    if not isinstance(value, str) or not value.strip():
        raise BadInput(f"stamp must be a non-empty string, got {value!r}")
    s = value.strip()
    m = re.fullmatch(r"(\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?) ([A-Z]{2,5})", s)
    if m:
        if m.group(2) not in TZ_OFFSETS:
            raise BadInput(f"unknown timezone abbreviation: {m.group(2)}")
        base = datetime.fromisoformat(m.group(1).replace(" ", "T"))
        return base.replace(tzinfo=timezone(timedelta(hours=TZ_OFFSETS[m.group(2)])))
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00").replace(" ", "T", 1))
    except ValueError:
        raise BadInput(f"unparseable stamp: {value!r}")
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def extract_entries(data):
    if isinstance(data, dict):
        for key in LIST_KEYS:
            if key in data:
                data = data[key]
                break
        else:
            raise BadInput("object input needs one of: " + ", ".join(LIST_KEYS))
    if not isinstance(data, list):
        raise BadInput("input must be a JSON list of file entries")
    if not data:
        raise BadInput("empty file list: refusing to pass an empty inventory")
    entries = []
    for i, entry in enumerate(data):
        if not isinstance(entry, dict):
            raise BadInput(f"entry {i}: must be an object, got {entry!r}")
        name = next((entry[k] for k in NAME_KEYS if isinstance(entry.get(k), str) and entry[k]), None)
        if name is None:
            raise BadInput(f"entry {i}: missing name/file/path")
        stamp = next((entry[k] for k in STAMP_KEYS if k in entry), None)
        if stamp is None:
            text = next((entry[k] for k in TEXT_KEYS if isinstance(entry.get(k), str)), None)
            if text is not None:
                found = STAMP_RE.search(text)
                stamp = found.group(0) if found else None
        entries.append({"name": name, "stamp": stamp})
    return entries


def check(entries, now, max_age_hours, future_skew_minutes=5):
    seen, results = set(), []
    for e in entries:
        row = {"name": e["name"], "stamp": e["stamp"], "age_hours": None}
        if e["name"] in seen:
            row["status"] = "DUPLICATE"
        elif e["stamp"] is None:
            row["status"] = "MISSING_STAMP"
        else:
            try:
                dt = parse_stamp(e["stamp"])
            except BadInput:
                row["status"] = "BAD_STAMP"
            else:
                age = (now - dt).total_seconds() / 3600
                row["age_hours"] = round(age, 3)
                if age < -future_skew_minutes / 60:
                    row["status"] = "FUTURE_STAMP"
                elif age > max_age_hours:
                    row["status"] = "STALE"
                else:
                    row["status"] = "FRESH"
        seen.add(e["name"])
        results.append(row)
    counts = {}
    for r in results:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    return {"now": now.isoformat(), "max_age_hours": max_age_hours,
            "count": len(results), "counts": counts, "files": results,
            "ok": counts.get("FRESH", 0) == len(results)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("path", nargs="?", default="-", help="JSON file list, or - for stdin")
    p.add_argument("--now", default=None, help="reference time (ISO-8601); default: now UTC")
    p.add_argument("--max-age-hours", type=float, default=24)
    args = p.parse_args(argv)
    try:
        if args.max_age_hours <= 0:
            raise BadInput("--max-age-hours must be positive")
        now = parse_stamp(args.now) if args.now else datetime.now(timezone.utc)
        raw = sys.stdin.read() if args.path == "-" else open(args.path, encoding="utf-8").read()
        report = check(extract_entries(json.loads(raw)), now, args.max_age_hours)
    except (BadInput, json.JSONDecodeError, OSError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
