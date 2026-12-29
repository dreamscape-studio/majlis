#!/usr/bin/env python3
"""I-519 ZIP path containment guard (read-only, stdlib only).

Checks that every entry of a delivery ZIP stays inside the declared
exclusive path. Rejects absolute paths (POSIX, Windows drive, UNC),
any ``..`` component, backslash separators, entries outside the
exclusive path (including sibling-prefix tricks), symlinks whose
target resolves outside the exclusive path, entries stored under a
symlinked directory component, special files, and duplicate entries.

Exit codes: 0 contained, 1 violation(s) found, 2 unreadable/absent
input, empty ZIP, or a missing/invalid exclusive path (fail closed,
no traceback). The guard never extracts anything.
"""

import argparse
import re
import stat
import sys
import zipfile

DRIVE_RE = re.compile(r"^[A-Za-z]:")


def normalize_exclusive(raw):
    """Return the exclusive path as a tuple of components, or None."""
    if not raw or "\\" in raw or "\x00" in raw:
        return None
    if raw.startswith("/") or DRIVE_RE.match(raw):
        return None
    parts = [p for p in raw.split("/") if p not in ("", ".")]
    if not parts or any(p == ".." for p in parts):
        return None
    return tuple(parts)


def is_inside(parts, exclusive):
    return len(parts) >= len(exclusive) and tuple(parts[: len(exclusive)]) == exclusive


def check_entry_name(name, exclusive):
    """Return (finding_code_or_None, normalized_parts_or_None)."""
    if not name or "\x00" in name:
        return "INVALID_ENTRY_PATH", None
    if "\\" in name:
        # ZIP names use '/'; a backslash is a separator on Windows
        # extractors and can smuggle traversal past a '/' check.
        return "BACKSLASH_PATH", None
    if name.startswith("/") or DRIVE_RE.match(name):
        return "ABSOLUTE_PATH", None
    raw_parts = name.split("/")
    if any(p == ".." for p in raw_parts):
        return "PATH_TRAVERSAL", None
    parts = [p for p in raw_parts if p not in ("", ".")]
    if not parts:
        return "INVALID_ENTRY_PATH", None
    if not is_inside(parts, exclusive):
        return "OUTSIDE_EXCLUSIVE_PATH", parts
    return None, parts


def resolve_symlink_target(entry_parts, target, exclusive):
    """Return a finding code if the symlink target escapes, else None."""
    if not target or "\x00" in target or "\\" in target:
        return "SYMLINK_ESCAPE"
    if target.startswith("/") or DRIVE_RE.match(target):
        return "SYMLINK_ESCAPE"
    # Resolve lexically against the symlink's directory.
    stack = list(entry_parts[:-1])
    for part in target.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            if not stack:
                return "SYMLINK_ESCAPE"
            stack.pop()
        else:
            stack.append(part)
    if not is_inside(stack, exclusive):
        return "SYMLINK_ESCAPE"
    return None


def check_zip(path, exclusive):
    """Return (exit_code, list_of_finding_lines)."""
    try:
        archive = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile):
        return 2, [f"UNREADABLE_ZIP {path}"]
    findings = []
    with archive:
        infos = archive.infolist()
        if not infos:
            return 2, [f"NO_ENTRIES {path}"]
        seen = {}
        symlink_dirs = set()
        entries = []
        for info in infos:
            code, parts = check_entry_name(info.filename, exclusive)
            entries.append((info, parts))
            if code:
                findings.append(f"{code} {info.filename!r}")
                continue
            key = "/".join(parts)
            if key in seen:
                findings.append(f"DUPLICATE_ENTRY {info.filename!r}")
            seen[key] = info
            mode = (info.external_attr >> 16) & 0xFFFF
            ftype = stat.S_IFMT(mode) if mode else 0
            if ftype == stat.S_IFLNK:
                symlink_dirs.add(key)
                if info.flag_bits & 0x1:
                    return 2, [f"UNREADABLE_ENTRY {info.filename!r}"]
                try:
                    target = archive.read(info).decode("utf-8", "surrogateescape")
                except (OSError, RuntimeError, zipfile.BadZipFile):
                    return 2, [f"UNREADABLE_ENTRY {info.filename!r}"]
                code = resolve_symlink_target(parts, target, exclusive)
                if code:
                    findings.append(f"{code} {info.filename!r} -> {target!r}")
            elif ftype and ftype not in (stat.S_IFREG, stat.S_IFDIR):
                findings.append(f"SPECIAL_FILE {info.filename!r}")
        # An entry stored under a symlinked component is extracted
        # through that link, so its lexical containment proves nothing.
        for info, parts in entries:
            if not parts:
                continue
            for cut in range(1, len(parts)):
                if "/".join(parts[:cut]) in symlink_dirs:
                    findings.append(
                        f"SYMLINK_PATH_COMPONENT {info.filename!r}"
                    )
                    break
    if findings:
        return 1, findings
    return 0, [f"OK {len(infos)} entries inside {'/'.join(exclusive)}/"]


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Fail if any ZIP entry escapes the exclusive path."
    )
    parser.add_argument("zip_path")
    parser.add_argument("--exclusive-path", required=True)
    args = parser.parse_args(argv)
    exclusive = normalize_exclusive(args.exclusive_path)
    if exclusive is None:
        print(f"INVALID_EXCLUSIVE_PATH {args.exclusive_path!r}")
        return 2
    code, lines = check_zip(args.zip_path, exclusive)
    for line in lines:
        print(line)
    return code


if __name__ == "__main__":
    sys.exit(main())
