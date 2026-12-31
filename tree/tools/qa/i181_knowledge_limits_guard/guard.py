#!/usr/bin/env python3
"""I-181 knowledge limits guard.

Reads a JSON inventory: {"files": [{"name": str, "bytes": int}, ...]}
(or a bare list). Fails closed (exit 1) when:
- a single file is over 20 MiB,
- the total is at or over 90% of 200 MiB (approaching), or over 200 MiB,
- two names collide after NFC + strip + casefold,
- an entry is malformed (missing/empty name, non-integer or negative bytes,
  bool bytes).
More than 200 files is never a violation by itself.
Exit 2: input unreadable or not valid JSON / wrong top-level shape,
including JSON nested so deeply that parsing hits RecursionError
(INVALID_INPUT, no traceback).
Exit 0: PASS.
"""
import json, sys, unicodedata

FILE_LIMIT = 20 * 1024 * 1024
TOTAL_LIMIT = 200 * 1024 * 1024
WARN_TOTAL = TOTAL_LIMIT * 9 // 10  # 90%

def check(files):
    problems = []
    seen = {}
    total = 0
    for i, entry in enumerate(files):
        if not isinstance(entry, dict):
            problems.append(f"MALFORMED_ENTRY index={i}")
            continue
        name = entry.get("name")
        size = entry.get("bytes")
        if not isinstance(name, str) or not name.strip():
            problems.append(f"MALFORMED_NAME index={i}")
            continue
        if isinstance(size, bool) or not isinstance(size, int) or size < 0:
            problems.append(f"MALFORMED_BYTES name={name!r}")
            continue
        key = unicodedata.normalize("NFC", name).strip().casefold()
        if key in seen:
            problems.append(f"DUPLICATE_NAME name={name!r} collides_with={seen[key]!r}")
        else:
            seen[key] = name
        if size > FILE_LIMIT:
            problems.append(f"FILE_TOO_LARGE name={name!r} bytes={size} limit={FILE_LIMIT}")
        total += size
    if total > TOTAL_LIMIT:
        problems.append(f"TOTAL_OVER_LIMIT total_bytes={total} limit={TOTAL_LIMIT}")
    elif total >= WARN_TOTAL:
        problems.append(f"APPROACHING_TOTAL_LIMIT total_bytes={total} warn_at={WARN_TOTAL} limit={TOTAL_LIMIT}")
    return problems, total

def main(argv):
    if len(argv) != 2:
        print("usage: guard.py <inventory.json>", file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as fh:
            data = json.load(fh)
    except RecursionError:
        # Deeply nested JSON (e.g. depth 10000+) exhausts the parser stack;
        # that is invalid input per contract, not a crash.
        print("INVALID_INPUT JSON nested too deeply (RecursionError)")
        return 2
    except (OSError, ValueError) as exc:
        print(f"INVALID_INPUT {exc}")
        return 2
    files = data.get("files") if isinstance(data, dict) else data
    if not isinstance(files, list):
        print("INVALID_INPUT top-level must be a list or {\"files\": [...]}")
        return 2
    try:
        problems, total = check(files)
    except RecursionError:
        print("INVALID_INPUT JSON nested too deeply (RecursionError)")
        return 2
    if problems:
        for p in problems:
            print(p)
        print(f"FAIL files={len(files)} total_bytes={total} problems={len(problems)}")
        return 1
    print(f"PASS files={len(files)} total_bytes={total}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
