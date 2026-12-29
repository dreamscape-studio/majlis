#!/usr/bin/env python3
"""I-349: Knowledge inventory guard.

Reads a manifest JSON and reports duplicate names, files over the per-file
limit, and the total against the total limit. Accepted manifest shapes:
a list of items, or an object with items/files (optionally nested under
"knowledge"), each item {"name": str, "bytes"|"size": int}.
Limits are MiB-based, matching Knowledge limits (20 MiB/file, 200 MiB total).
Exit codes: 0 = clean, 1 = violations found, 2 = bad input (fail-closed).
Output is JSON on stdout.
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

MIB = 1024 * 1024
DEFAULT_PER_FILE = 20 * MIB
DEFAULT_TOTAL = 200 * MIB


class BadInput(Exception):
    pass


def extract_items(data):
    if isinstance(data, list):
        items = data
    elif isinstance(data, dict):
        node = data.get("knowledge", data)
        if not isinstance(node, dict):
            raise BadInput("knowledge node is not an object")
        items = node.get("items", node.get("files"))
        if items is None:
            raise BadInput("manifest object has no items/files list")
    else:
        raise BadInput("manifest root must be a list or object")
    if not isinstance(items, list):
        raise BadInput("items/files is not a list")
    return items


def parse_items(items):
    parsed = []
    for i, item in enumerate(items):
        if not isinstance(item, dict):
            raise BadInput(f"item {i} is not an object")
        name = item.get("name")
        if not isinstance(name, str) or not name:
            raise BadInput(f"item {i} has no non-empty string name")
        size = item.get("bytes", item.get("size"))
        if isinstance(size, bool) or not isinstance(size, int):
            raise BadInput(f"item {i} ({name}) size is not an integer")
        if size < 0:
            raise BadInput(f"item {i} ({name}) size is negative")
        parsed.append({"name": name, "bytes": size})
    return parsed


def check(parsed, per_file=DEFAULT_PER_FILE, total_limit=DEFAULT_TOTAL):
    counts = Counter(p["name"] for p in parsed)
    duplicates = [
        {"name": name, "count": count}
        for name, count in sorted(counts.items()) if count > 1
    ]
    oversize = [
        {"name": p["name"], "bytes": p["bytes"], "limit_bytes": per_file}
        for p in parsed if p["bytes"] > per_file
    ]
    total = sum(p["bytes"] for p in parsed)
    violations = []
    if duplicates:
        violations.append("duplicate_names")
    if oversize:
        violations.append("oversize_files")
    if total > total_limit:
        violations.append("total_over_limit")
    return {
        "file_count": len(parsed),
        "total_bytes": total,
        "total_limit_bytes": total_limit,
        "total_remaining_bytes": total_limit - total,
        "per_file_limit_bytes": per_file,
        "duplicates": duplicates,
        "oversize": oversize,
        "violations": violations,
        "ok": not violations,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("manifest", help="path to manifest JSON")
    ap.add_argument("--per-file-mib", type=float, default=20.0)
    ap.add_argument("--total-mib", type=float, default=200.0)
    a = ap.parse_args(argv)
    if a.per_file_mib <= 0 or a.total_mib <= 0:
        print(json.dumps({"error": "limits must be positive"}))
        return 2
    try:
        text = Path(a.manifest).read_text(encoding="utf-8")
        data = json.loads(text)
        parsed = parse_items(extract_items(data))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, BadInput) as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False))
        return 2
    report = check(parsed, int(a.per_file_mib * MIB), int(a.total_mib * MIB))
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
