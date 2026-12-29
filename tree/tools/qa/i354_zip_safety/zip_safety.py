#!/usr/bin/env python3
"""Audit ZIP archives for extraction safety, stdlib only, no extraction.

Reads only the central directory. Flags escaping/absolute entry paths,
backslashes, dot segments, duplicate names, symlinks and other special
files, encrypted entries, and size/ratio limit breaches. JSON on stdout.
Exit 0 = clean, 1 = violations found, 2 = bad input (fail-closed).
No installs, no network, nothing is extracted.
"""
import argparse
import json
import re
import stat
import sys
import zipfile
from pathlib import Path

MB = 1024 * 1024
DEFAULTS = {
    "max_entries": 10000,
    "max_entry_bytes": 20 * MB,      # group knowledge per-file limit
    "max_total_bytes": 200 * MB,     # group knowledge total limit
    "max_archive_bytes": 200 * MB,
    "max_ratio": 100.0,              # uncompressed / compressed
    "ratio_floor_bytes": 1 * MB,     # ratio checked only above this size
}
DRIVE_RE = re.compile(r"^[A-Za-z]:")


def entry_violations(info, limits):
    """Return a list of violation codes for one central-directory entry."""
    name = info.filename
    out = []
    if not name:
        out.append("empty_name")
        return out
    if "\x00" in name:
        out.append("nul_in_name")
    if "\\" in name:
        out.append("backslash_in_name")
    if name.startswith("/") or name.startswith("\\") or DRIVE_RE.match(name):
        out.append("absolute_path")
    parts = name.replace("\\", "/").split("/")
    if ".." in parts:
        out.append("escaping_path")
    if "." in parts:
        out.append("dot_segment")
    if any(part == "" for part in parts[:-1]):
        out.append("empty_segment")
    # Unix file type lives in the high 16 bits of external_attr when the
    # archive was created on Unix (create_system == 3). A zero type means
    # the creator recorded no type (common for Windows-made archives).
    if info.create_system == 3:
        mode = info.external_attr >> 16
        ftype = stat.S_IFMT(mode)
        if ftype == stat.S_IFLNK:
            out.append("symlink")
        elif ftype not in (0, stat.S_IFREG, stat.S_IFDIR):
            out.append("special_file")
    if info.flag_bits & 0x1:
        out.append("encrypted_entry")
    if info.file_size > limits["max_entry_bytes"]:
        out.append("entry_too_large")
    if (info.file_size > limits["ratio_floor_bytes"]
            and info.compress_size > 0
            and info.file_size / info.compress_size > limits["max_ratio"]):
        out.append("suspicious_ratio")
    if name.endswith("/") and info.file_size > 0:
        out.append("directory_with_data")
    return out


def audit(path, limits):
    p = Path(path)
    try:
        archive_bytes = p.stat().st_size
    except OSError as e:
        return {"file": str(path), "ok": False,
                "error": f"stat failed: {e.strerror or e}"}
    if not p.is_file():
        return {"file": str(path), "ok": False, "error": "not a regular file"}
    try:
        with zipfile.ZipFile(p) as zf:
            infos = zf.infolist()
    except (zipfile.BadZipFile, OSError, EOFError) as e:
        return {"file": str(path), "ok": False,
                "error": f"not a readable ZIP: {e}"}
    violations = []
    seen = {}
    total = 0
    for info in infos:
        total += info.file_size
        codes = entry_violations(info, limits)
        if info.filename in seen:
            codes.append("duplicate_name")
        seen[info.filename] = seen.get(info.filename, 0) + 1
        for code in codes:
            violations.append({"entry": info.filename, "code": code,
                               "file_size": info.file_size,
                               "compress_size": info.compress_size})
    archive_codes = []
    if len(infos) > limits["max_entries"]:
        archive_codes.append("too_many_entries")
    if total > limits["max_total_bytes"]:
        archive_codes.append("total_too_large")
    if archive_bytes > limits["max_archive_bytes"]:
        archive_codes.append("archive_too_large")
    for code in archive_codes:
        violations.append({"entry": None, "code": code,
                           "file_size": total,
                           "compress_size": archive_bytes})
    return {
        "file": str(path), "ok": not violations,
        "archive_bytes": archive_bytes, "entries": len(infos),
        "total_uncompressed_bytes": total,
        "violations": violations,
    }


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("max_entries", "max_entry_bytes", "max_total_bytes",
                "max_archive_bytes", "ratio_floor_bytes"):
        parser.add_argument("--" + key.replace("_", "-"), type=int,
                            default=DEFAULTS[key])
    parser.add_argument("--max-ratio", type=float,
                        default=DEFAULTS["max_ratio"])
    parser.add_argument("files", nargs="*")
    args = parser.parse_args(argv)
    limits = {k: getattr(args, k) for k in DEFAULTS}
    if not args.files or any(v <= 0 for v in limits.values()):
        print(json.dumps({"ok": False,
                          "error": "usage: zip_safety.py [limits] FILE.zip [...]"
                                   " (all limits must be positive)"}))
        return 2
    results = [audit(f, limits) for f in args.files]
    if any("error" in r for r in results):
        print(json.dumps({"ok": False, "limits": limits,
                          "results": results}, ensure_ascii=False))
        return 2
    ok = all(r["ok"] for r in results)
    print(json.dumps({"ok": ok, "limits": limits, "results": results},
                     ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
