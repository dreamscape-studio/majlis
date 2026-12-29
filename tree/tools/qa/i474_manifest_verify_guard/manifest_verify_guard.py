#!/usr/bin/env python3
"""I-474: verify a MANIFEST.sha256 against the files in a directory.

Usage: manifest_verify_guard.py <directory> [--manifest NAME]
Exit 0 when every listed file exists with a matching SHA-256 and no
unlisted file is present; exit 1 with one `CODE path` line per problem.
The manifest itself is never required to list itself.
"""
import hashlib
import re
import sys
from pathlib import Path, PurePosixPath

LINE = re.compile(r"^([0-9a-fA-F]{64})[ \t]+\*?(.+)$")


def verify(root: Path, manifest_name: str = "MANIFEST.sha256") -> list[str]:
    problems: list[str] = []
    manifest = root / manifest_name
    if not manifest.is_file():
        return [f"MANIFEST_MISSING {manifest_name}"]
    listed: dict[str, str] = {}
    for raw in manifest.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = LINE.match(line)
        if not m:
            problems.append(f"MANIFEST_MALFORMED {line[:80]}")
            continue
        digest, rel = m.group(1).lower(), m.group(2).strip()
        pure = PurePosixPath(rel)
        if pure.is_absolute() or ".." in pure.parts or "\\" in rel:
            problems.append(f"UNSAFE_PATH {rel}")
            continue
        if rel in listed:
            problems.append(f"DUPLICATE_ENTRY {rel}")
            continue
        listed[rel] = digest
    if not listed and not problems:
        problems.append(f"EMPTY_MANIFEST {manifest_name}")
    for rel, digest in sorted(listed.items()):
        target = root / rel
        if not target.is_file():
            problems.append(f"FILE_MISSING {rel}")
        elif hashlib.sha256(target.read_bytes()).hexdigest() != digest:
            problems.append(f"HASH_MISMATCH {rel}")
    for path in sorted(root.rglob("*")):
        if path.is_file():
            rel = path.relative_to(root).as_posix()
            if rel != manifest_name and rel not in listed:
                problems.append(f"EXTRA_FILE {rel}")
    return problems


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: manifest_verify_guard.py <directory> [--manifest NAME]")
        return 2
    name = "MANIFEST.sha256"
    if "--manifest" in argv:
        name = argv[argv.index("--manifest") + 1]
    problems = verify(Path(argv[1]), name)
    for p in problems:
        print(p)
    if problems:
        print(f"FAIL {len(problems)} problem(s)")
        return 1
    print("OK manifest verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
