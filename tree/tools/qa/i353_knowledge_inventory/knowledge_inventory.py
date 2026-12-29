#!/usr/bin/env python3
"""I-353: audit a Knowledge inventory JSON list.

Checks duplicate names, any single file over the per-file limit
(default 20 MiB) and a total over the group limit (default 200 MiB).
Fail-closed: malformed input exits 2, problems exit 1, clean exits 0.

Accepted input shapes:
  - a JSON list of items
  - {"items": [...]} / {"files": [...]} / {"knowledge": {"items": [...]}}
Each item is an object with a name ("name" or "filename") and a byte
size ("size", "sizeBytes" or "bytes") as a non-negative integer.
"""
import argparse
import json
import sys
from collections import Counter

DEFAULT_MAX_FILE = 20 * 1024 * 1024
DEFAULT_MAX_TOTAL = 200 * 1024 * 1024


class InvalidInput(Exception):
    pass


def extract_items(data):
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in ("items", "files"):
            if isinstance(data.get(key), list):
                return data[key]
        knowledge = data.get("knowledge")
        if isinstance(knowledge, dict) and isinstance(knowledge.get("items"), list):
            return knowledge["items"]
    raise InvalidInput("input must be a list or an object holding items/files/knowledge.items")


def parse_item(item, index):
    if not isinstance(item, dict):
        raise InvalidInput(f"item {index} is not an object")
    name = item.get("name", item.get("filename"))
    if not isinstance(name, str) or not name.strip():
        raise InvalidInput(f"item {index} has no usable name")
    size = None
    for key in ("size", "sizeBytes", "bytes"):
        if key in item:
            size = item[key]
            break
    if size is None:
        raise InvalidInput(f"item {index} ({name}) has no size")
    if isinstance(size, bool) or not isinstance(size, int):
        raise InvalidInput(f"item {index} ({name}) size is not an integer")
    if size < 0:
        raise InvalidInput(f"item {index} ({name}) size is negative")
    return name, size


def audit(data, max_file=DEFAULT_MAX_FILE, max_total=DEFAULT_MAX_TOTAL):
    if max_file <= 0 or max_total <= 0:
        raise InvalidInput("limits must be positive")
    items = extract_items(data)
    if not items:
        raise InvalidInput("inventory is empty")
    parsed = [parse_item(item, i) for i, item in enumerate(items)]
    counts = Counter(name for name, _ in parsed)
    duplicates = [
        {"name": name, "count": count}
        for name, count in sorted(counts.items())
        if count > 1
    ]
    oversized = [
        {"name": name, "size": size, "limit": max_file}
        for name, size in parsed
        if size > max_file
    ]
    total = sum(size for _, size in parsed)
    over_total = total > max_total
    ok = not duplicates and not oversized and not over_total
    return {
        "ok": ok,
        "count": len(parsed),
        "total_bytes": total,
        "max_file_bytes": max_file,
        "max_total_bytes": max_total,
        "duplicates": duplicates,
        "duplicate_count": len(duplicates),
        "oversized": oversized,
        "oversized_count": len(oversized),
        "over_total": over_total,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Audit a Knowledge inventory JSON list.")
    parser.add_argument("path", help="JSON file to audit, or - for stdin")
    parser.add_argument("--max-file-bytes", type=int, default=DEFAULT_MAX_FILE)
    parser.add_argument("--max-total-bytes", type=int, default=DEFAULT_MAX_TOTAL)
    args = parser.parse_args(argv)
    try:
        raw = sys.stdin.read() if args.path == "-" else open(args.path, encoding="utf-8").read()
        data = json.loads(raw)
        report = audit(data, args.max_file_bytes, args.max_total_bytes)
    except (OSError, ValueError, InvalidInput) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
