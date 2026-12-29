#!/usr/bin/env python3
"""Verify local files against a sha256+size manifest. Stdlib only.

Manifest formats (auto-detected):
  text lines:  <sha256>  <size>  <path>
               <sha256>  <path>          (size optional, classic sha256sum)
  JSON: list, or {"items": [...]}/{"files": [...]}, each entry
        {"path"|"name": str, "sha256": hex64, "bytes"|"size": int (optional)}
Blank lines and lines starting with '#' are ignored in text form.
Paths are resolved under --base (default: the manifest's directory);
absolute paths and paths escaping the base are rejected (fail-closed).
Exit: 0 all match, 1 any mismatch/missing, 2 bad input. Output: JSON.
"""
import argparse, hashlib, json, sys
from pathlib import Path

def bad(msg):
    print(json.dumps({"ok": False, "error": "INVALID_INPUT", "detail": msg}, ensure_ascii=False))
    return 2

def parse_text(text):
    entries = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 2)
        if len(parts) < 2:
            raise ValueError(f"line {lineno}: expected '<sha256> [<size>] <path>'")
        digest = parts[0].lower()
        if len(parts) == 3 and parts[1].isdigit():
            size, path = int(parts[1]), parts[2].strip()
        elif len(parts) == 2:
            size, path = None, parts[1].strip()
        else:
            raise ValueError(f"line {lineno}: size must be a non-negative integer")
        if path.startswith("*"):  # sha256sum binary marker
            path = path[1:]
        entries.append({"path": path, "sha256": digest, "size": size})
    return entries

def parse_json(text):
    data = json.loads(text)
    if isinstance(data, dict):
        data = data.get("items", data.get("files"))
    if not isinstance(data, list):
        raise ValueError("JSON manifest must be a list or {items|files: [...]}")
    entries = []
    for i, e in enumerate(data):
        if not isinstance(e, dict):
            raise ValueError(f"entry {i}: not an object")
        path = e.get("path", e.get("name"))
        size = e.get("bytes", e.get("size"))
        entries.append({"path": path, "sha256": e.get("sha256"), "size": size})
    return entries

def validate(entries):
    seen = set()
    for e in entries:
        p, d, s = e["path"], e["sha256"], e["size"]
        if not isinstance(p, str) or not p.strip():
            raise ValueError("entry with missing/empty path")
        if not isinstance(d, str) or len(d) != 64 or any(c not in "0123456789abcdefABCDEF" for c in d):
            raise ValueError(f"{p}: sha256 must be 64 hex chars")
        e["sha256"] = d.lower()
        if s is not None and (isinstance(s, bool) or not isinstance(s, int) or s < 0):
            raise ValueError(f"{p}: size must be a non-negative integer")
        if p in seen:
            raise ValueError(f"duplicate path in manifest: {p}")
        seen.add(p)
    if not entries:
        raise ValueError("manifest has no entries")
    return entries

def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def verify(entries, base):
    base = base.resolve()
    results = []
    for e in entries:
        rel = Path(e["path"])
        item = {"path": e["path"], "expected_sha256": e["sha256"], "expected_size": e["size"]}
        if rel.is_absolute():
            item.update(status="PATH_REJECTED", detail="absolute path")
        else:
            target = (base / rel).resolve()
            if base not in target.parents and target != base:
                item.update(status="PATH_REJECTED", detail="escapes base directory")
            elif not target.exists():
                item.update(status="MISSING")
            elif not target.is_file():
                item.update(status="NOT_A_FILE")
            else:
                actual_size = target.stat().st_size
                item["actual_size"] = actual_size
                if e["size"] is not None and actual_size != e["size"]:
                    item["status"] = "SIZE_MISMATCH"
                else:
                    actual = sha256_of(target)
                    item["actual_sha256"] = actual
                    item["status"] = "OK" if actual == e["sha256"] else "HASH_MISMATCH"
        results.append(item)
    ok = all(r["status"] == "OK" for r in results)
    return {"ok": ok, "checked": len(results),
            "problems": sum(1 for r in results if r["status"] != "OK"),
            "results": results}

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("manifest")
    ap.add_argument("--base", default=None, help="base directory (default: manifest dir)")
    args = ap.parse_args(argv)
    mpath = Path(args.manifest)
    try:
        text = mpath.read_text(encoding="utf-8")
    except OSError as exc:
        return bad(f"cannot read manifest: {exc}")
    try:
        stripped = text.lstrip()
        entries = parse_json(text) if stripped[:1] in "[{" else parse_text(text)
        entries = validate(entries)
    except (ValueError, RecursionError) as exc:
        return bad(str(exc))
    base = Path(args.base) if args.base else mpath.resolve().parent
    report = verify(entries, base)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1

if __name__ == "__main__":
    sys.exit(main())
