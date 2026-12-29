#!/usr/bin/env python3
"""I-366: flag a single numeric value mixing Western and Eastern Arabic digits.

Western digits: 0-9. Eastern Arabic digits: U+0660..U+0669 and
U+06F0..U+06F9. A "value" is a maximal run of digits joined by single
internal separators (. , : / -) that sit between digits, so ١٢٣ and 123
pass, while ١٢3 and 12٣ and ١.2 fail. Exit 0 clean, 1 violations,
2 usage/input error (fail closed: missing, empty, or non-UTF-8 input).
"""
import argparse, json, re, sys

WEST = "0-9"
EAST = "\u0660-\u0669\u06f0-\u06f9"
TOKEN = re.compile(rf"[{WEST}{EAST}]+(?:[.,:/-][{WEST}{EAST}]+)*")
WEST_RE = re.compile(rf"[{WEST}]")
EAST_RE = re.compile(rf"[{EAST}]")

def scan(text, source):
    out = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for m in TOKEN.finditer(line):
            tok = m.group(0)
            if WEST_RE.search(tok) and EAST_RE.search(tok):
                out.append({"source": source, "line": lineno,
                            "column": m.start() + 1, "value": tok})
    return out

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("files", nargs="*", help="UTF-8 text files; '-' or none = stdin")
    ap.add_argument("--format", choices=("text", "json"), default="text")
    args = ap.parse_args(argv)
    names = args.files or ["-"]
    violations, errors = [], []
    for name in names:
        try:
            if name == "-":
                raw = sys.stdin.buffer.read()
            else:
                with open(name, "rb") as fh:
                    raw = fh.read()
        except OSError as exc:
            errors.append(f"{name}: {exc.strerror or exc}"); continue
        if not raw.strip():
            errors.append(f"{name}: empty input"); continue
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            errors.append(f"{name}: not valid UTF-8"); continue
        violations.extend(scan(text, name))
    if errors:
        for e in errors:
            print(f"ERROR {e}", file=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps({"ok": not violations, "violations": violations},
                         ensure_ascii=False))
    else:
        for v in violations:
            print(f"{v['source']}:{v['line']}:{v['column']}: mixed digits in value {v['value']!r}")
        if not violations:
            print("OK no mixed-digit values")
    return 1 if violations else 0

if __name__ == "__main__":
    raise SystemExit(main())
