#!/usr/bin/env python3
"""I-190 ZIP delivery guard.

Inspects a delivery ZIP's central directory and entry hashes in memory;
never extracts anything to disk. Fails closed (exit 1) on:
- absolute paths (POSIX, Windows drive, or backslash separators),
- directory traversal (``..`` components),
- symlink entries (unix file type in external attributes),
- duplicate entry names,
- entries outside the required scope prefix,
- MANIFEST.sha256 mismatch: listed set != entries (minus the manifest
  itself), a malformed manifest line, a duplicate manifest line for the
  same name (whether the hashes agree or differ), or a hash mismatch.
Exit 2: unreadable / not a ZIP / bad usage. Exit 0: PASS.
Usage: guard.py <delivery.zip> --scope <prefix/> [--manifest MANIFEST.sha256]
"""
import argparse, hashlib, re, sys, zipfile

SHA_LINE = re.compile(r"^([0-9a-f]{64})[ \t]+\*?(.+)$")

def check(zf, scope, manifest_name):
    problems = []
    infos = zf.infolist()
    names = [i.filename for i in infos]
    seen = set()
    for info in infos:
        name = info.filename
        if name in seen:
            problems.append(f"DUPLICATE_ENTRY name={name!r}")
        seen.add(name)
        if name.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:", name) or "\\" in name:
            problems.append(f"ABSOLUTE_OR_BACKSLASH_PATH name={name!r}")
        if ".." in name.split("/"):
            problems.append(f"TRAVERSAL name={name!r}")
        mode = (info.external_attr >> 16) & 0o170000
        if mode == 0o120000:
            problems.append(f"SYMLINK_ENTRY name={name!r}")
        if scope and not name.startswith(scope):
            problems.append(f"OUT_OF_SCOPE name={name!r} scope={scope!r}")
    manifest_path = scope + manifest_name if scope else manifest_name
    files = {n for n in names if not n.endswith("/")}
    if manifest_path not in files:
        problems.append(f"MANIFEST_MISSING name={manifest_path!r}")
        return problems
    try:
        text = zf.read(manifest_path).decode("utf-8")
    except (KeyError, UnicodeDecodeError, RuntimeError) as exc:
        problems.append(f"MANIFEST_UNREADABLE {exc}")
        return problems
    listed = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        m = SHA_LINE.match(line.strip())
        if not m:
            problems.append(f"MANIFEST_MALFORMED_LINE line={line[:80]!r}")
            continue
        name = m.group(2).strip()
        if name in listed:
            problems.append(f"MANIFEST_DUPLICATE_LINE name={name!r}")
            continue
        listed[name] = m.group(1)
    expected = files - {manifest_path}
    for missing in sorted(expected - set(listed)):
        problems.append(f"MANIFEST_UNLISTED name={missing!r}")
    for extra in sorted(set(listed) - expected):
        problems.append(f"MANIFEST_EXTRA name={extra!r}")
    for name in sorted(expected & set(listed)):
        digest = hashlib.sha256(zf.read(name)).hexdigest()
        if digest != listed[name]:
            problems.append(f"MANIFEST_HASH_MISMATCH name={name!r}")
    return problems

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("zip_path")
    ap.add_argument("--scope", required=True, help="required entry prefix, ending in /")
    ap.add_argument("--manifest", default="MANIFEST.sha256")
    args = ap.parse_args(argv)
    scope = args.scope if args.scope.endswith("/") else args.scope + "/"
    try:
        zf = zipfile.ZipFile(args.zip_path)
    except (OSError, zipfile.BadZipFile) as exc:
        print(f"INVALID_ZIP {exc}")
        return 2
    with zf:
        problems = check(zf, scope, args.manifest)
        count = len(zf.infolist())
    if problems:
        for p in problems:
            print(p)
        print(f"FAIL entries={count} problems={len(problems)}")
        return 1
    print(f"PASS entries={count} scope={scope}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
