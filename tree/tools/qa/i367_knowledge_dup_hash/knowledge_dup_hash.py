#!/usr/bin/env python3
"""I-367: report duplicate content hashes and same-name/different-size
entries in a knowledge inventory. Read-only, stdlib only, fail-closed.

Input JSON: a list of items, {"items": [...]}, or the Pachat shape
{"knowledge": {"items": [...]}}. Each item needs a non-empty string
"name" and a non-negative integer size ("bytes" preferred, else integer
"size"). A content hash is optional ("sha256", "hash", or
"content_hash"); when present it must be 64 hex chars. Items without a
hash are counted as unhashed and cannot join a duplicate-hash group.
Exit: 0 clean, 1 findings, 2 malformed input (fail closed).
"""
import json
import re
import sys
from collections import defaultdict

HASH_RE = re.compile(r"^[0-9a-fA-F]{64}$")
HASH_KEYS = ("sha256", "hash", "content_hash")


class Malformed(Exception):
    pass


def load_items(data):
    if isinstance(data, dict) and isinstance(data.get("knowledge"), dict):
        data = data["knowledge"]
    if isinstance(data, dict):
        data = data.get("items")
    if not isinstance(data, list) or not data:
        raise Malformed("inventory must be a non-empty list of items")
    items = []
    for i, raw in enumerate(data):
        if not isinstance(raw, dict):
            raise Malformed(f"item {i}: not an object")
        name = raw.get("name")
        if not isinstance(name, str) or not name.strip():
            raise Malformed(f"item {i}: missing or empty name")
        size = raw.get("bytes", raw.get("size"))
        if isinstance(size, bool) or not isinstance(size, int) or size < 0:
            raise Malformed(f"item {i}: size/bytes must be a non-negative integer")
        digest = None
        for key in HASH_KEYS:
            if key in raw and raw[key] is not None:
                digest = raw[key]
                break
        if digest is not None:
            if not isinstance(digest, str) or not HASH_RE.match(digest):
                raise Malformed(f"item {i}: hash must be 64 hex chars")
            digest = digest.lower()
        items.append({"name": name, "size": size, "sha256": digest})
    return items


def analyze(items):
    by_hash = defaultdict(list)
    by_name = defaultdict(list)
    for it in items:
        if it["sha256"]:
            by_hash[it["sha256"]].append(it)
        by_name[it["name"].casefold()].append(it)
    findings = []
    for digest in sorted(by_hash):
        group = by_hash[digest]
        if len(group) > 1:
            findings.append({
                "code": "DUPLICATE_HASH",
                "sha256": digest,
                "count": len(group),
                "entries": sorted(
                    ({"name": g["name"], "size": g["size"]} for g in group),
                    key=lambda e: (e["name"], e["size"])),
            })
    for key in sorted(by_name):
        group = by_name[key]
        sizes = sorted({g["size"] for g in group})
        if len(group) > 1 and len(sizes) > 1:
            findings.append({
                "code": "SAME_NAME_DIFFERENT_SIZE",
                "name": key,
                "variants": sorted({g["name"] for g in group}),
                "sizes": sizes,
                "count": len(group),
            })
    findings.sort(key=lambda f: (f["code"], f.get("sha256") or f["name"]))
    return {
        "status": "FAIL" if findings else "PASS",
        "items": len(items),
        "hashed": sum(1 for it in items if it["sha256"]),
        "unhashed": sum(1 for it in items if not it["sha256"]),
        "findings": findings,
    }


def main(argv):
    if len(argv) != 2:
        print(json.dumps({"status": "ERROR", "error": "usage: knowledge_dup_hash.py <inventory.json>"}))
        return 2
    try:
        with open(argv[1], encoding="utf-8") as fh:
            data = json.load(fh)
        report = analyze(load_items(data))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, Malformed) as exc:
        print(json.dumps({"status": "ERROR", "error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(report, ensure_ascii=False, sort_keys=True))
    return 1 if report["findings"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
