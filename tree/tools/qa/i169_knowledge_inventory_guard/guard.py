#!/usr/bin/env python3
"""I-169 Knowledge inventory guard (stdlib only, no network).

Input: JSON list of {"name": str, "bytes": int} entries, or an object
{"files": [...]}. Fails closed (exit 1) on duplicate names, a file over
20 MiB, a total at/over 90% of 200 MiB (approaching) or over 200 MiB,
and on any malformed entry. More than 200 files is NOT a violation.
Exit 2: unreadable file / invalid JSON / wrong top-level shape.
"""
import json
import sys
import unicodedata

MIB = 1024 * 1024
PER_FILE_LIMIT = 20 * MIB
TOTAL_LIMIT = 200 * MIB
APPROACHING_RATIO = 0.90


def normalize(name):
    return unicodedata.normalize("NFC", name.strip()).casefold()


def check(entries):
    issues = []
    if not isinstance(entries, list):
        return ["INVALID_INVENTORY: top level must be a list or {\"files\": [...]}"]
    seen = {}
    total = 0
    for i, e in enumerate(entries):
        if not isinstance(e, dict):
            issues.append(f"INVALID_ENTRY[{i}]: not an object")
            continue
        name = e.get("name")
        size = e.get("bytes", e.get("size"))
        if not isinstance(name, str) or not name.strip():
            issues.append(f"INVALID_NAME[{i}]: missing or empty name")
            continue
        if isinstance(size, bool) or not isinstance(size, int) or size < 0:
            issues.append(f"INVALID_SIZE[{i}] {name}: bytes must be a non-negative integer")
            continue
        key = normalize(name)
        if key in seen:
            issues.append(f"DUPLICATE_NAME: {name} duplicates {seen[key]}")
        else:
            seen[key] = name
        if size > PER_FILE_LIMIT:
            issues.append(
                f"FILE_TOO_LARGE: {name} is {size} bytes, over per-file limit {PER_FILE_LIMIT}"
            )
        total += size
    if total > TOTAL_LIMIT:
        issues.append(f"TOTAL_LIMIT_EXCEEDED: total {total} bytes over {TOTAL_LIMIT}")
    elif total >= int(TOTAL_LIMIT * APPROACHING_RATIO):
        issues.append(
            f"APPROACHING_TOTAL_LIMIT: total {total} bytes is at/over "
            f"{int(APPROACHING_RATIO*100)}% of {TOTAL_LIMIT}"
        )
    return issues


def main(argv):
    if len(argv) != 2:
        print("usage: guard.py <inventory.json>", file=sys.stderr)
        return 2
    try:
        with open(argv[1], "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(f"UNREADABLE: {exc}", file=sys.stderr)
        return 2
    entries = data.get("files") if isinstance(data, dict) else data
    if entries is None:
        print("UNREADABLE: object without a 'files' list", file=sys.stderr)
        return 2
    issues = check(entries)
    if issues:
        for issue in issues:
            print(f"FAIL {issue}")
        return 1
    total = sum(e.get("bytes", e.get("size")) for e in entries)
    print(f"PASS files={len(entries)} total_bytes={total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
