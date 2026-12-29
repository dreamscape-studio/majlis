#!/usr/bin/env python3
"""Guard an exported Knowledge file inventory against size limits.

Stdlib only, read-only: nothing is deleted, moved, or fetched. Input is a
JSON list of {"name": str, "size": int} entries (bytes), or an object with a
"files" list of the same. Fails closed: duplicate names, any file over
20 MiB, a total over 200 MiB, or a missing required file are violations.
The number of files is NOT a limit. Malformed input exits 2.
Exit 0 = pass, 1 = violations, 2 = bad input. JSON verdict on stdout.
"""
import json
import sys

MAX_FILE_BYTES = 20 * 1024 * 1024
MAX_TOTAL_BYTES = 200 * 1024 * 1024
REQUIRED = ("STUDIO.md", "TASK-LIST.md", "IMPLEMENTATION-LANES.md")


class BadInput(Exception):
    pass


def parse_inventory(data):
    if isinstance(data, dict):
        data = data.get("files")
    if not isinstance(data, list) or not data:
        raise BadInput("inventory must be a non-empty list or {files: [...]}")
    entries = []
    for i, item in enumerate(data):
        if not isinstance(item, dict):
            raise BadInput(f"entry {i} is not an object")
        name = item.get("name")
        size = item.get("size", item.get("size_bytes"))
        if not isinstance(name, str) or not name.strip():
            raise BadInput(f"entry {i} has no valid name")
        if isinstance(size, bool) or not isinstance(size, int) or size < 0:
            raise BadInput(f"entry {i} ({name}) has no valid integer size")
        entries.append((name, size))
    return entries


def check(entries):
    violations = []
    seen = {}
    total = 0
    for name, size in entries:
        total += size
        seen[name] = seen.get(name, 0) + 1
        if size > MAX_FILE_BYTES:
            violations.append({"code": "FILE_TOO_LARGE", "name": name,
                               "size": size, "limit": MAX_FILE_BYTES})
    for name in sorted(n for n, c in seen.items() if c > 1):
        violations.append({"code": "DUPLICATE_NAME", "name": name,
                           "count": seen[name]})
    for name in REQUIRED:
        if name not in seen:
            violations.append({"code": "MISSING_REQUIRED", "name": name})
    if total > MAX_TOTAL_BYTES:
        violations.append({"code": "TOTAL_TOO_LARGE", "total": total,
                           "limit": MAX_TOTAL_BYTES})
    return {
        "verdict": "FAIL" if violations else "PASS",
        "file_count": len(entries),
        "total_bytes": total,
        "max_file_bytes": MAX_FILE_BYTES,
        "max_total_bytes": MAX_TOTAL_BYTES,
        "required": list(REQUIRED),
        "violations": violations,
    }


def main(argv):
    if len(argv) != 2:
        print(json.dumps({"verdict": "ERROR",
                          "error": "usage: knowledge_guard.py <inventory.json|->"}))
        return 2
    try:
        raw = sys.stdin.read() if argv[1] == "-" else open(argv[1], encoding="utf-8").read()
        result = check(parse_inventory(json.loads(raw)))
    except (OSError, ValueError, BadInput) as exc:
        print(json.dumps({"verdict": "ERROR", "error": str(exc)}))
        return 2
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0 if result["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
