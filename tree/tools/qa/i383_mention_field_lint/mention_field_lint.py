#!/usr/bin/env python3
"""I-383: read-only lint of the mention field in delivery text.

A mention is an @Name token not glued to a preceding word character
(so an email address does not count), where Name is letters/digits/
underscore/hyphen, optionally followed by a space and a number
(e.g. @Leader, @Muse 16). Per input: no mention at all, or the same
mention repeated, is a violation (exit 1). Missing, empty, or
non-UTF-8 input fails closed (exit 2). Clean input exits 0.
"""
import argparse, json, re, sys
from collections import Counter

MENTION = re.compile(r"(?<![\w@])@([A-Za-z\u0600-\u06FF][\w-]*)(?: (\d+))?")

def mentions_in(text):
    out = []
    for m in MENTION.finditer(text):
        name = m.group(1) + ((" " + m.group(2)) if m.group(2) else "")
        line = text.count("\n", 0, m.start()) + 1
        col = m.start() - (text.rfind("\n", 0, m.start()))
        out.append({"mention": "@" + name, "line": line, "column": col})
    return out

def scan(text, source):
    found = mentions_in(text)
    violations = []
    if not found:
        violations.append({"source": source, "kind": "absent",
                           "detail": "no mention found"})
    counts = Counter(f["mention"] for f in found)
    for mention, n in sorted(counts.items()):
        if n > 1:
            spots = [f for f in found if f["mention"] == mention]
            violations.append({"source": source, "kind": "duplicate",
                               "mention": mention, "count": n,
                               "positions": [{"line": s["line"],
                                              "column": s["column"]}
                                             for s in spots]})
    return violations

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
            if v["kind"] == "absent":
                print(f"{v['source']}: absent mention")
            else:
                spots = ",".join(f"{p['line']}:{p['column']}"
                                 for p in v["positions"])
                print(f"{v['source']}: duplicate mention {v['mention']} "
                      f"x{v['count']} at {spots}")
        if not violations:
            print("OK mentions present and unique")
    return 1 if violations else 0

if __name__ == "__main__":
    raise SystemExit(main())
