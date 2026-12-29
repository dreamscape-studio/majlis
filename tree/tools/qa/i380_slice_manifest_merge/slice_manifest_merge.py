#!/usr/bin/env python3
"""Merge per-slice SHA-256 manifests, failing closed on any conflict.

Each input manifest is in sha256sum format, one entry per line:
    <64 hex chars><space><space-or-*><relative path>
A single space or a tab is also accepted as the separator. Paths may
contain spaces. Blank lines are ignored; a manifest with no entries
is malformed.

Paths are normalized before merging: a leading "./" is stripped and
"." segments and repeated "/" collapse, so "a//b", "./a/b" and
"a/./b" are the same path. Hashes are lower-cased. Identical
(path, hash) entries across slices deduplicate. The same normalized
path with two different hashes is a conflict.

Exit codes (fail closed):
    0  merged cleanly; merged manifest on stdout (sorted by path),
       or written to --out (which must not already exist)
    1  at least one path/hash conflict; nothing is merged or written
    2  malformed input: unreadable/non-UTF-8/empty manifest, bad hash,
       missing separator, empty/absolute/parent-escaping/backslash
       path, duplicate --out target, or bad usage

With --format json a single JSON object is printed instead:
{"ok": bool, "entries": [...], "conflicts": [...], "errors": [...]}
"""
import argparse
import json
import re
import sys
from pathlib import Path

LINE_RE = re.compile(r"^([0-9a-fA-F]{64})[ \t](?:[ *])?(\S.*)$")
HASHISH_RE = re.compile(r"^[0-9a-fA-F]+[ \t]")


def normalize_path(raw):
    """Return normalized relative path, or None if it must be rejected."""
    if not raw or raw != raw.strip():
        return None
    if "\\" in raw or "\x00" in raw:
        return None
    if raw.startswith("/") or re.match(r"^[A-Za-z]:", raw):
        return None
    parts = []
    for seg in raw.split("/"):
        if seg in ("", "."):
            continue
        if seg == "..":
            return None
        parts.append(seg)
    if not parts:
        return None
    return "/".join(parts)


def parse_manifest(path):
    """Return (entries, errors); entries are (normalized_path, hash)."""
    try:
        data = Path(path).read_bytes()
    except OSError as exc:
        return [], [f"{path}: unreadable ({exc.strerror or exc})"]
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return [], [f"{path}: not valid UTF-8"]
    entries, errors = [], []
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        m = LINE_RE.match(line)
        if not m:
            why = "hash is not exactly 64 hex chars" if HASHISH_RE.match(line) \
                else "not '<64 hex>  <path>' format"
            errors.append(f"{path}:{lineno}: malformed line ({why})")
            continue
        norm = normalize_path(m.group(2))
        if norm is None:
            errors.append(f"{path}:{lineno}: rejected path {m.group(2)!r}")
            continue
        entries.append((norm, m.group(1).lower()))
    if not entries and not errors:
        errors.append(f"{path}: empty manifest (no entries)")
    return entries, errors


def merge(manifest_paths):
    """Return (merged_dict, conflicts, errors)."""
    merged, origin, conflicts, errors = {}, {}, [], []
    for mp in manifest_paths:
        entries, errs = parse_manifest(mp)
        errors.extend(errs)
        for path, digest in entries:
            if path in merged and merged[path] != digest:
                conflicts.append(
                    f"{path}: {merged[path]} (from {origin[path]}) "
                    f"vs {digest} (from {mp})")
            elif path not in merged:
                merged[path], origin[path] = digest, mp
    return merged, conflicts, errors


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("manifests", nargs="+", help="slice manifest files")
    ap.add_argument("--out", help="write merged manifest here (must not exist)")
    ap.add_argument("--format", choices=("text", "json"), default="text")
    args = ap.parse_args(argv)

    merged, conflicts, errors = merge(args.manifests)
    ok = not conflicts and not errors
    lines = [f"{merged[p]}  {p}" for p in sorted(merged)]

    if ok and args.out:
        out = Path(args.out)
        if out.exists():
            errors.append(f"{args.out}: already exists, refusing to overwrite")
            ok = False
        else:
            try:
                out.write_text("\n".join(lines) + "\n", encoding="utf-8")
            except OSError as exc:
                errors.append(f"{args.out}: cannot write ({exc.strerror or exc})")
                ok = False

    if args.format == "json":
        print(json.dumps({
            "ok": ok,
            "entries": [{"path": p, "sha256": merged[p]} for p in sorted(merged)]
                       if ok else [],
            "conflicts": conflicts,
            "errors": errors,
        }, ensure_ascii=False, indent=2))
    else:
        for e in errors:
            print(f"ERROR {e}", file=sys.stderr)
        for c in conflicts:
            print(f"CONFLICT {c}", file=sys.stderr)
        if ok and not args.out:
            print("\n".join(lines))
    if errors:
        return 2
    if conflicts:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
