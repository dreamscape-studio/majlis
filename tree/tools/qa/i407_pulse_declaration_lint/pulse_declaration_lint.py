#!/usr/bin/env python3
"""I-407: pulse declaration lint (read-only, stdlib only).

Checks that an agent pulse text declares: an unread count, a pulse
type, a task number (I-###), and the remaining usage limit or an
explicit NOT KNOWN. Missing declarations exit 1 with codes only
(MISSING_UNREAD / MISSING_PULSE_TYPE / MISSING_TASK_NUMBER /
MISSING_LIMIT_DECLARATION); input text is never echoed. Missing,
empty or non-UTF-8 input exits 2, fail closed; in a batch 2
dominates 1. One JSON line per input file on stdout.
"""
import json
import re
import sys

UNREAD_RE = re.compile(r"(?:غير\s*المقروء|unread)\s*[:：=]?\s*\d+", re.I)
PULSE_TYPE_RE = re.compile(r"(?:نوع\s*النبضة|pulse\s*type)\s*[:：]", re.I)
TASK_RE = re.compile(r"\bI-\d{3,}\b")
LIMIT_RE = re.compile(
    r"(?:المتبقي|remaining)\s*[:：]?\s*\d+\s*%|NOT\s+KNOWN", re.I)


def lint_file(path):
    try:
        data = open(path, "rb").read()
    except OSError:
        return {"file": path, "ok": False, "error": "UNREADABLE"}, 2
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return {"file": path, "ok": False, "error": "NON_UTF8"}, 2
    if not text.strip():
        return {"file": path, "ok": False, "error": "EMPTY_FILE"}, 2
    violations = []
    if not UNREAD_RE.search(text):
        violations.append("MISSING_UNREAD")
    if not PULSE_TYPE_RE.search(text):
        violations.append("MISSING_PULSE_TYPE")
    if not TASK_RE.search(text):
        violations.append("MISSING_TASK_NUMBER")
    if not LIMIT_RE.search(text):
        violations.append("MISSING_LIMIT_DECLARATION")
    return ({"file": path, "ok": not violations,
             "violations": violations}, 1 if violations else 0)


def main(argv):
    if not argv:
        print(json.dumps({"ok": False, "error": "NO_INPUT"}))
        return 2
    worst = 0
    for path in argv:
        result, code = lint_file(path)
        print(json.dumps(result, ensure_ascii=False))
        if code == 2:
            worst = 2
        elif code == 1 and worst == 0:
            worst = 1
    return worst


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
