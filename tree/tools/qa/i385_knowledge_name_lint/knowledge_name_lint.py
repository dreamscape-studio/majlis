#!/usr/bin/env python3
"""I-385: read-only lint of a Knowledge filename list (one name per line).

Clean -> exit 0. Exact duplicate or unsafe name -> exit 1, naming the
offending name and line. Missing/empty/binary/non-UTF-8 input -> exit 2
(fail closed); in a batch, 2 dominates 1. JSON per file on stdout.
Unsafe: leading/trailing whitespace, backslash, '/' path separator,
absolute or drive-letter path, '.'/'..' component, control characters,
or an empty name line.
"""
import json
import re
import sys

DRIVE = re.compile(r"^[A-Za-z]:")


def violations_for(names):
    seen = {}
    out = []
    for lineno, name in enumerate(names, 1):
        codes = []
        if name == "":
            codes.append("EMPTY_NAME")
        else:
            if name != name.strip():
                codes.append("EDGE_WHITESPACE")
            if "\\" in name:
                codes.append("BACKSLASH")
            if "/" in name:
                codes.append("PATH_SEPARATOR")
            if name.startswith("/") or DRIVE.match(name):
                codes.append("ABSOLUTE_PATH")
            parts = re.split(r"[/\\]", name.strip())
            if any(p in (".", "..") for p in parts):
                codes.append("DOT_COMPONENT")
            if any(ord(c) < 32 or ord(c) == 127 for c in name):
                codes.append("CONTROL_CHAR")
        if name in seen:
            codes.append("DUPLICATE_NAME")
        else:
            seen[name] = lineno
        for code in codes:
            out.append({"line": lineno, "name": name, "code": code,
                        "first_line": seen[name] if code == "DUPLICATE_NAME" else None})
    return out


def check(path):
    try:
        data = open(path, "rb").read()
    except OSError:
        return {"file": path, "ok": False, "error": "UNREADABLE"}, 2
    if not data.strip():
        return {"file": path, "ok": False, "error": "EMPTY_FILE"}, 2
    if b"\x00" in data:
        return {"file": path, "ok": False, "error": "BINARY_FILE"}, 2
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return {"file": path, "ok": False, "error": "NON_UTF8"}, 2
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()  # final newline is not an extra empty name
    names = [ln[:-1] if ln.endswith("\r") else ln for ln in lines]
    if not names:
        return {"file": path, "ok": False, "error": "EMPTY_FILE"}, 2
    v = violations_for(names)
    result = {"file": path, "ok": not v, "names": len(names), "violations": v}
    return result, (1 if v else 0)


def main(argv):
    if not argv:
        print(json.dumps({"ok": False, "error": "USAGE: knowledge_name_lint.py LIST [LIST...]"}))
        return 2
    worst = 0
    for path in argv:
        result, code = check(path)
        print(json.dumps(result, ensure_ascii=False))
        worst = max(worst, code)
    return worst


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
