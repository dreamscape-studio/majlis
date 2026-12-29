#!/usr/bin/env python3
"""Knowledge size guard (I-336, Muse 13).

Fail-closed check of a Knowledge file list (name + size):
- total size over 200 MiB (209715200 bytes, the limitBytes Pachat reports) fails;
- any single file over 20 MiB (20971520 bytes) fails;
- a duplicate file name (case-insensitive, matching Pachat replace semantics) fails;
- a file count over 200 is never a violation by itself;
- malformed input (missing/invalid name or size, negative, bool, duplicate
  JSON keys, unparseable JSON) fails closed with exit 2, never a pass.

Input: a JSON file path, or "-" for stdin. Accepted shapes:
  [{"name": "a.md", "bytes": 123}, ...]
  {"items": [...] } / {"files": [...]}  (extra keys ignored)
Size may be "bytes" or "size_bytes" (int), or "size" as int or a string
like "3 KB" / "1.5 MB" / "512 B" (1024-based, as Pachat displays).
Notes/links without a byte size must be filtered out by the caller;
an entry with no usable size is invalid input (fail closed), not skipped.

Exit codes: 0 = pass, 1 = violations found, 2 = invalid input.
Output: one JSON object on stdout.
"""
import json
import re
import sys

TOTAL_LIMIT = 200 * 1024 * 1024   # 209715200
FILE_LIMIT = 20 * 1024 * 1024     # 20971520
_SIZE_RE = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*(B|KB|MB|GB)\s*$", re.IGNORECASE)
_UNITS = {"B": 1, "KB": 1024, "MB": 1024**2, "GB": 1024**3}


class InvalidInput(Exception):
    pass


def _no_dup_keys(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise InvalidInput(f"duplicate JSON key: {k!r}")
        obj[k] = v
    return obj


def parse_size(entry, idx):
    for key in ("bytes", "size_bytes"):
        if key in entry:
            v = entry[key]
            if isinstance(v, bool) or not isinstance(v, int):
                raise InvalidInput(f"entry {idx}: {key} must be an int, got {type(v).__name__}")
            if v < 0:
                raise InvalidInput(f"entry {idx}: {key} is negative ({v})")
            return v
    if "size" in entry:
        v = entry["size"]
        if isinstance(v, bool):
            raise InvalidInput(f"entry {idx}: size must not be bool")
        if isinstance(v, int):
            if v < 0:
                raise InvalidInput(f"entry {idx}: size is negative ({v})")
            return v
        if isinstance(v, str):
            m = _SIZE_RE.match(v)
            if not m:
                raise InvalidInput(f"entry {idx}: unparseable size {v!r}")
            return int(float(m.group(1)) * _UNITS[m.group(2).upper()])
        raise InvalidInput(f"entry {idx}: size has unsupported type {type(v).__name__}")
    raise InvalidInput(f"entry {idx}: no bytes/size_bytes/size field (fail closed, not skipped)")


def check(data):
    if isinstance(data, dict):
        items = None
        for key in ("items", "files"):
            if key in data:
                items = data[key]
                break
        if items is None:
            raise InvalidInput("object input needs an 'items' or 'files' list")
    elif isinstance(data, list):
        items = data
    else:
        raise InvalidInput(f"top level must be a list or object, got {type(data).__name__}")
    if not isinstance(items, list):
        raise InvalidInput("items/files must be a list")

    violations = []
    seen = {}
    total = 0
    largest = None
    for idx, entry in enumerate(items):
        if not isinstance(entry, dict):
            raise InvalidInput(f"entry {idx}: must be an object")
        name = entry.get("name")
        if not isinstance(name, str) or not name.strip():
            raise InvalidInput(f"entry {idx}: name must be a non-empty string")
        size = parse_size(entry, idx)
        total += size
        if largest is None or size > largest[1]:
            largest = (name, size)
        if size > FILE_LIMIT:
            violations.append({"rule": "file_too_large", "name": name,
                               "bytes": size, "limit": FILE_LIMIT})
        key = name.casefold()
        if key in seen:
            violations.append({"rule": "duplicate_name", "name": name,
                               "first_seen_as": seen[key]})
        else:
            seen[key] = name
    if total > TOTAL_LIMIT:
        violations.append({"rule": "total_too_large", "total_bytes": total,
                           "limit": TOTAL_LIMIT})
    # NOTE: len(items) > 200 is deliberately never a violation.
    return {
        "ok": not violations,
        "file_count": len(items),
        "total_bytes": total,
        "total_limit": TOTAL_LIMIT,
        "file_limit": FILE_LIMIT,
        "largest": ({"name": largest[0], "bytes": largest[1]} if largest else None),
        "violations": violations,
    }


def main(argv):
    if len(argv) != 2:
        print(json.dumps({"ok": False, "error": "usage: knowledge_size_guard.py <list.json|->"}))
        return 2
    try:
        raw = sys.stdin.read() if argv[1] == "-" else open(argv[1], encoding="utf-8").read()
        data = json.loads(raw, object_pairs_hook=_no_dup_keys)
        result = check(data)
    except (InvalidInput, json.JSONDecodeError, OSError, UnicodeDecodeError) as e:
        print(json.dumps({"ok": False, "error": f"invalid input (fail closed): {e}"}))
        return 2
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
