#!/usr/bin/env python3
"""Lint manifest paths against an exclusive prefix.

Stdlib only, read-only. Input is a sha256 manifest (lines of
"hash  path", "hash size path", or bare paths) or "-" for stdin;
the exclusive prefix is given with --prefix. Every path must lie
inside the prefix, with no ".." segment, no absolute path, and no
duplicates. Violations: OUTSIDE_PREFIX, PARENT_SEGMENT,
ABSOLUTE_PATH, DUPLICATE_PATH (fail closed). Empty/malformed input
or a missing --prefix exits 2.
Exit 0 = pass, 1 = violations, 2 = bad input. JSON verdict on stdout.
Usage: manifest_path_lint.py --prefix tools/qa/x/ <MANIFEST|->
"""
import json
import re
import sys

HASH = re.compile(r"^[0-9a-fA-F]{64}$")


class BadInput(Exception):
    pass


def parse_paths(text):
    if not isinstance(text, str) or not text.strip():
        raise BadInput("manifest is empty")
    paths = []
    for lineno, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if HASH.match(parts[0]):
            if len(parts) == 2:
                path = parts[1].lstrip("*")
            elif len(parts) == 3 and parts[1].isdigit():
                path = parts[2]
            else:
                raise BadInput(f"line {lineno} is malformed")
        elif len(parts) == 1:
            path = parts[0]
        else:
            raise BadInput(f"line {lineno} is malformed")
        paths.append(path)
    if not paths:
        raise BadInput("manifest has no paths")
    return paths


def check(paths, prefix):
    if not prefix or prefix.startswith("/") or ".." in prefix.split("/"):
        raise BadInput("prefix must be a relative path without ..")
    norm = prefix if prefix.endswith("/") else prefix + "/"
    violations = []
    seen = {}
    for path in paths:
        if path.startswith("/") or re.match(r"^[A-Za-z]:[\\/]", path):
            violations.append({"code": "ABSOLUTE_PATH", "path": path})
            continue
        if ".." in path.split("/"):
            violations.append({"code": "PARENT_SEGMENT", "path": path})
            continue
        if not path.startswith(norm):
            violations.append({"code": "OUTSIDE_PREFIX", "path": path})
        seen[path] = seen.get(path, 0) + 1
    for path in sorted(seen):
        if seen[path] > 1:
            violations.append({"code": "DUPLICATE_PATH", "path": path,
                               "count": seen[path]})
    return violations


def main(argv):
    args = argv[1:]
    prefix = None
    if "--prefix" in args:
        pos = args.index("--prefix")
        if pos + 1 >= len(args):
            print(json.dumps({"verdict": "ERROR", "error": "--prefix needs a path"}))
            return 2
        prefix = args[pos + 1]
        args = args[:pos] + args[pos + 2:]
    if prefix is None or len(args) != 1:
        print(json.dumps({"verdict": "ERROR",
                          "error": "usage: manifest_path_lint.py --prefix PREFIX <MANIFEST|->"}))
        return 2
    try:
        raw = sys.stdin.read() if args[0] == "-" else open(args[0], encoding="utf-8").read()
        paths = parse_paths(raw)
        violations = check(paths, prefix)
    except (OSError, UnicodeDecodeError, BadInput) as exc:
        print(json.dumps({"verdict": "ERROR", "error": str(exc)},
                         ensure_ascii=False))
        return 2
    print(json.dumps({"verdict": "FAIL" if violations else "PASS",
                      "prefix": prefix, "path_count": len(paths),
                      "violations": violations}, ensure_ascii=False))
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
