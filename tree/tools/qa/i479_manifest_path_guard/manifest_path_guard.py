#!/usr/bin/env python3
"""I-479: verify a MANIFEST.sha256, normalizing listed paths.

Fixes the non-blocking notes from the I-474 review: ``./a.txt`` and
``sub//b.txt`` in a manifest now match the on-disk relative path instead of
producing a false EXTRA_FILE, ``--manifest`` without a value is a usage
error (exit 2), and ``__pycache__`` directories are excluded from the
extra-file scan. Unsafe listed paths (absolute, ``..``, backslash, or
empty after normalization) are still rejected fail-closed.

Usage: manifest_path_guard.py <directory> [--manifest NAME]
Exit 0 when every listed file exists with a matching SHA-256 and no
unlisted file is present; exit 1 with one ``CODE path`` line per problem;
exit 2 on usage errors. The manifest itself never lists itself.
"""
import argparse
import hashlib
import re
import sys
from pathlib import Path, PurePosixPath

LINE = re.compile(r"^([0-9a-fA-F]{64})[ \t]+\*?(.+)$")


def normalize(rel: str) -> str | None:
    """Return the canonical POSIX relative path, or None if unsafe.

    Collapses redundant separators and ``.`` segments (``./a.txt`` ->
    ``a.txt``, ``sub//b.txt`` -> ``sub/b.txt``). Rejects absolute paths,
    backslashes, ``..`` segments, and paths that normalize to nothing.
    """
    if "\\" in rel or PurePosixPath(rel).is_absolute():
        return None
    parts = [p for p in rel.split("/") if p not in ("", ".")]
    if not parts or ".." in parts:
        return None
    return "/".join(parts)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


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
        norm = normalize(rel)
        if norm is None:
            problems.append(f"UNSAFE_PATH {rel}")
            continue
        if norm in listed:
            problems.append(f"DUPLICATE_ENTRY {norm}")
            continue
        listed[norm] = digest
    if not listed and not problems:
        problems.append(f"EMPTY_MANIFEST {manifest_name}")
    for rel, digest in sorted(listed.items()):
        target = root / rel
        if not target.is_file():
            problems.append(f"FILE_MISSING {rel}")
        elif _sha256(target) != digest:
            problems.append(f"HASH_MISMATCH {rel}")
    manifest_rel = normalize(manifest_name.replace("\\", "/")) or manifest_name
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel_path = path.relative_to(root)
        if "__pycache__" in rel_path.parts:
            continue
        rel = rel_path.as_posix()
        if rel != manifest_rel and rel not in listed:
            problems.append(f"EXTRA_FILE {rel}")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="manifest_path_guard.py",
        description="Verify a MANIFEST.sha256 against a directory, "
                    "normalizing listed paths.")
    parser.add_argument("directory", help="directory containing the manifest")
    parser.add_argument("--manifest", default="MANIFEST.sha256",
                        help="manifest file name (default MANIFEST.sha256)")
    args = parser.parse_args(argv)
    problems = verify(Path(args.directory), args.manifest)
    for p in problems:
        print(p)
    if problems:
        print(f"FAIL {len(problems)} problem(s)")
        return 1
    print("OK manifest verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
