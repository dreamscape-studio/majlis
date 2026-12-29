#!/usr/bin/env python3
"""I-413 Knowledge manifest guard (Muse 17).
Validates a MANIFEST.sha256: every entry unique, sha256 well-formed
(64 lowercase/uppercase hex), referenced file present under root and
hash-matching. Fail-closed: duplicate, missing, malformed, empty or
mismatched entries all fail. Exit 0 ok, 1 violations, 2 usage/io."""
import hashlib, re, sys
from pathlib import Path
LINE = re.compile(r"^([0-9a-fA-F]{64})[ \t]+\*?(.+?)\s*$")
def check(manifest: Path, root: Path, required=()):
    errs, seen = [], {}
    if not manifest.is_file():
        return [f"MISSING_MANIFEST {manifest}"]
    lines = [l for l in manifest.read_text(encoding="utf-8", errors="strict").splitlines() if l.strip() and not l.lstrip().startswith("#")]
    if not lines:
        return ["EMPTY_MANIFEST"]
    for n, line in enumerate(lines, 1):
        m = LINE.match(line)
        if not m:
            errs.append(f"MALFORMED line {n}: {line!r}"); continue
        digest, rel = m.group(1).lower(), m.group(2).strip()
        if rel in seen:
            errs.append(f"DUPLICATE_ENTRY {rel} lines {seen[rel]} and {n}"); continue
        seen[rel] = n
        p = (root / rel)
        if Path(rel).is_absolute() or ".." in Path(rel).parts:
            errs.append(f"UNSAFE_PATH {rel}"); continue
        if not p.is_file():
            errs.append(f"MISSING_FILE {rel}"); continue
        actual = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual != digest:
            errs.append(f"HASH_MISMATCH {rel}")
    for r in required:
        if r not in seen:
            errs.append(f"MISSING_ENTRY {r}")
    return errs
def main(argv):
    req, args = [], []
    i = 0
    while i < len(argv):
        if argv[i] == "--require" and i + 1 < len(argv):
            req.append(argv[i+1]); i += 2
        else:
            args.append(argv[i]); i += 1
    if len(args) != 2:
        print("usage: knowledge_manifest_guard.py MANIFEST ROOT [--require PATH]...", file=sys.stderr); return 2
    manifest, root = Path(args[0]), Path(args[1])
    if not manifest.is_file():
        print(f"MISSING_MANIFEST {manifest}"); return 2
    if not root.is_dir():
        print(f"MISSING_ROOT {root}"); return 2
    try:
        errs = check(manifest, root, req)
    except (OSError, UnicodeDecodeError) as e:
        print(f"IO_ERROR {e}"); return 2
    if errs:
        print("\n".join(errs)); return 1
    print("OK manifest entries unique, sha256 well-formed, files present and matching")
    return 0
if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
