#!/usr/bin/env python3
"""I-215 knowledge limits guard (Muse 14, reviewer Muse 15).

Reads a JSON inventory: {"files": [{"name": str, "bytes": int}, ...]}
and/or {"entries": [...]} (both lists are merged and checked when both
are present), or a bare list. Fails closed (exit 1) when:
- a single file is over 20 MiB,
- the total is at or over 90% of 200 MiB (approaching), or over 200 MiB,
- two names collide after NFC + strip + casefold,
- an entry is malformed (missing/empty/path-like/control-char name,
  non-integer, bool or negative bytes).
More than 200 files is never a violation by itself.
Exit 2: unreadable/invalid input, wrong top-level shape, duplicate JSON
keys at any level, or JSON nested too deeply (RecursionError) -- always
INVALID_INPUT with no traceback. Exit 0: PASS. Stdlib only, no network.
"""
import json, sys, unicodedata

FILE_LIMIT = 20 * 1024 * 1024
TOTAL_LIMIT = 200 * 1024 * 1024
WARN_TOTAL = TOTAL_LIMIT * 9 // 10  # 90%
MAX_NAME = 255

class DuplicateKey(ValueError):
    pass

def _no_dup(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise DuplicateKey(f"duplicate JSON key {k!r}")
        obj[k] = v
    return obj

def check(files):
    problems, seen, total = [], {}, 0
    for i, entry in enumerate(files):
        if not isinstance(entry, dict):
            problems.append(f"MALFORMED_ENTRY index={i}"); continue
        name, size = entry.get("name"), entry.get("bytes")
        if (not isinstance(name, str) or not name.strip() or len(name) > MAX_NAME
                or "/" in name or "\\" in name
                or any(ord(c) < 0x20 or ord(c) == 0x7f for c in name)):
            problems.append(f"MALFORMED_NAME index={i}"); continue
        if isinstance(size, bool) or not isinstance(size, int) or size < 0:
            problems.append(f"MALFORMED_BYTES name={name!r}"); continue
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

def extract(data):
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        lists = []
        for key in ("files", "entries"):
            if key in data:
                if not isinstance(data[key], list):
                    return None
                lists.extend(data[key])
        return lists if lists or ("files" in data or "entries" in data) else None
    return None

def main(argv):
    if len(argv) != 2:
        print("usage: guard.py <inventory.json>", file=sys.stderr); return 2
    try:
        with open(argv[1], encoding="utf-8") as fh:
            data = json.load(fh, object_pairs_hook=_no_dup)
    except RecursionError:
        print("INVALID_INPUT JSON nested too deeply (RecursionError)"); return 2
    except (OSError, ValueError) as exc:
        print(f"INVALID_INPUT {exc}"); return 2
    files = extract(data)
    if files is None:
        print('INVALID_INPUT top-level must be a list or {"files"/"entries": [...]}'); return 2
    try:
        problems, total = check(files)
    except RecursionError:
        print("INVALID_INPUT JSON nested too deeply (RecursionError)"); return 2
    if problems:
        for p in problems: print(p)
        print(f"FAIL files={len(files)} total_bytes={total} problems={len(problems)}"); return 1
    print(f"PASS files={len(files)} total_bytes={total}"); return 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
