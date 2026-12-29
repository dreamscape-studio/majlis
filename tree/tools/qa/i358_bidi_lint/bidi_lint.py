#!/usr/bin/env python3
"""I-358: lint JSON translation files for dangerous/unbalanced bidi controls.

Arabic UI strings legitimately use bidi marks (LRM/RLM/ALM) and balanced
isolates (LRI/RLI/FSI ... PDI) around embedded names or numbers. They
should never carry embeddings or overrides (LRE/RLE/LRO/RLO ... PDF):
those are the Trojan-Source class of controls that can make displayed
text differ from logical text. This tool walks every string value (and
key) in a JSON document and reports:

  - override_control    U+202D LRO / U+202E RLO, always flagged
  - embedding_control   U+202A LRE / U+202B RLE, always flagged
  - deprecated_format   U+206A..U+206F deprecated format controls
  - stray_pdf           U+202C PDF with no embedding open (or closing an isolate)
  - stray_pdi           U+2069 PDI with no isolate open (or closing an embedding)
  - unclosed_isolate    isolate opener never closed by PDI in the same string
  - unclosed_embedding  embedding/override opener never closed by PDF
  - key_control         any bidi control inside a JSON object key

Marks (U+200E, U+200F, U+061C) and balanced isolates are allowed and
counted. Fail-closed: malformed input exits 2, issues exit 1, clean 0.
Standard library only.
"""
import argparse
import json
import sys

NAMES = {
    0x200E: "LRM", 0x200F: "RLM", 0x061C: "ALM",
    0x202A: "LRE", 0x202B: "RLE", 0x202C: "PDF",
    0x202D: "LRO", 0x202E: "RLO",
    0x2066: "LRI", 0x2067: "RLI", 0x2068: "FSI", 0x2069: "PDI",
}
MARKS = {0x200E, 0x200F, 0x061C}
EMBEDDINGS = {0x202A, 0x202B}
OVERRIDES = {0x202D, 0x202E}
ISOLATES = {0x2066, 0x2067, 0x2068}
PDF = 0x202C
PDI = 0x2069
DEPRECATED = set(range(0x206A, 0x2070))
ALL_CONTROLS = MARKS | EMBEDDINGS | OVERRIDES | ISOLATES | {PDF, PDI} | DEPRECATED

ARABIC_RANGES = ((0x0600, 0x06FF), (0x0750, 0x077F), (0x08A0, 0x08FF),
                 (0xFB50, 0xFDFF), (0xFE70, 0xFEFE))


class InvalidInput(Exception):
    pass


def has_arabic(text):
    return any(lo <= ord(ch) <= hi for ch in text for lo, hi in ARABIC_RANGES)


def check_string(text, path, issues):
    """Append issue dicts for one string; return (marks, isolates) counts."""
    arabic = has_arabic(text)
    marks = isolates = 0
    stack = []  # entries: ("embedding"|"isolate", codepoint, index)

    def flag(kind, cp, index):
        issues.append({
            "path": path, "kind": kind,
            "codepoint": "U+%04X" % cp, "name": NAMES.get(cp, "DEPRECATED"),
            "index": index, "has_arabic": arabic,
        })

    for index, ch in enumerate(text):
        cp = ord(ch)
        if cp in MARKS:
            marks += 1
        elif cp in OVERRIDES:
            flag("override_control", cp, index)
            stack.append(("embedding", cp, index))
        elif cp in EMBEDDINGS:
            flag("embedding_control", cp, index)
            stack.append(("embedding", cp, index))
        elif cp in ISOLATES:
            isolates += 1
            stack.append(("isolate", cp, index))
        elif cp == PDF:
            if stack and stack[-1][0] == "embedding":
                stack.pop()
            else:
                flag("stray_pdf", cp, index)
        elif cp == PDI:
            if stack and stack[-1][0] == "isolate":
                stack.pop()
            else:
                flag("stray_pdi", cp, index)
        elif cp in DEPRECATED:
            flag("deprecated_format", cp, index)
    for kind, cp, index in stack:
        flag("unclosed_isolate" if kind == "isolate" else "unclosed_embedding",
             cp, index)
    return marks, isolates


def walk(node, path, issues, stats):
    if isinstance(node, dict):
        for key, value in node.items():
            for index, ch in enumerate(key):
                if ord(ch) in ALL_CONTROLS:
                    issues.append({
                        "path": path, "kind": "key_control",
                        "codepoint": "U+%04X" % ord(ch),
                        "name": NAMES.get(ord(ch), "DEPRECATED"),
                        "index": index, "has_arabic": has_arabic(key),
                    })
            walk(value, "%s.%s" % (path, key), issues, stats)
    elif isinstance(node, list):
        for i, value in enumerate(node):
            walk(value, "%s[%d]" % (path, i), issues, stats)
    elif isinstance(node, str):
        stats["strings_checked"] += 1
        if has_arabic(node):
            stats["arabic_strings"] += 1
        marks, isolates = check_string(node, path, issues)
        stats["marks"] += marks
        stats["isolates"] += isolates
    # numbers / booleans / null carry no text and are ignored


def lint(data):
    if not isinstance(data, (dict, list, str)):
        raise InvalidInput("top level must be an object, array or string")
    issues = []
    stats = {"strings_checked": 0, "arabic_strings": 0, "marks": 0, "isolates": 0}
    walk(data, "$", issues, stats)
    if stats["strings_checked"] == 0:
        raise InvalidInput("no strings found to lint")
    return {"ok": not issues, **stats, "issues": issues,
            "issue_count": len(issues)}


def load(raw):
    def no_dupes(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise InvalidInput("duplicate key: %r" % key)
            obj[key] = value
        return obj
    return json.loads(raw, object_pairs_hook=no_dupes)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Lint JSON translation strings for bidi controls.")
    parser.add_argument("path", help="JSON file to lint, or - for stdin")
    args = parser.parse_args(argv)
    try:
        raw = sys.stdin.read() if args.path == "-" else \
            open(args.path, encoding="utf-8").read()
        report = lint(load(raw))
    except (OSError, ValueError, InvalidInput) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
