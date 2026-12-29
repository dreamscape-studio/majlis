#!/usr/bin/env python3
"""I-404: Knowledge size guard (read-only, stdlib only).

Input: inventory JSON, either {"files": [{"name": str, "size": int}]}
or a bare list of such objects; size is bytes (non-negative int,
booleans/floats rejected), extra keys ignored.

Rejects (exit 1, codes with entry index/size/limit only, input names
never echoed): a single file over 20 MB (FILE_TOO_LARGE), a total
over 200 MB (TOTAL_TOO_LARGE), a duplicate name case-insensitively
(DUPLICATE_NAME). 1 MB = 1024*1024 bytes; exactly at a limit passes.
More than 200 files is never a violation. Missing/empty/non-UTF-8/
invalid-JSON/invalid-schema input exits 2, fail closed; in a batch
2 dominates 1. One JSON line per input file on stdout.
"""
import json
import sys

MB = 1024 * 1024
FILE_LIMIT = 20 * MB
TOTAL_LIMIT = 200 * MB


def _err(path, code):
    return {"file": path, "ok": False, "error": code}, 2


def guard_file(path):
    try:
        data = open(path, "rb").read()
    except OSError:
        return _err(path, "UNREADABLE")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return _err(path, "NON_UTF8")
    if not text.strip():
        return _err(path, "EMPTY_FILE")
    try:
        doc = json.loads(text)
    except (ValueError, RecursionError):
        return _err(path, "INVALID_JSON")
    entries = doc.get("files") if isinstance(doc, dict) else doc
    if not isinstance(entries, list):
        return _err(path, "INVALID_SCHEMA")
    parsed = []
    for entry in entries:
        if not isinstance(entry, dict):
            return _err(path, "INVALID_SCHEMA")
        name, size = entry.get("name"), entry.get("size")
        if not isinstance(name, str) or not name.strip():
            return _err(path, "INVALID_SCHEMA")
        if isinstance(size, bool) or not isinstance(size, int) or size < 0:
            return _err(path, "INVALID_SCHEMA")
        parsed.append((name, size))
    violations, seen, total = [], {}, 0
    for i, (name, size) in enumerate(parsed):
        total += size
        key = name.strip().casefold()
        if key in seen:
            violations.append({"index": i, "first_index": seen[key],
                               "code": "DUPLICATE_NAME"})
        else:
            seen[key] = i
        if size > FILE_LIMIT:
            violations.append({"index": i, "size": size,
                               "code": "FILE_TOO_LARGE",
                               "limit": FILE_LIMIT})
    if total > TOTAL_LIMIT:
        violations.append({"index": None, "size": total,
                           "code": "TOTAL_TOO_LARGE",
                           "limit": TOTAL_LIMIT})
    return ({"file": path, "ok": not violations, "files": len(parsed),
             "total_bytes": total, "violations": violations},
            1 if violations else 0)


def main(argv):
    if not argv:
        print(json.dumps({"ok": False, "error": "NO_INPUT"}))
        return 2
    worst = 0
    for path in argv:
        result, code = guard_file(path)
        print(json.dumps(result, ensure_ascii=False))
        if code == 2:
            worst = 2
        elif code == 1 and worst == 0:
            worst = 1
    return worst


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
