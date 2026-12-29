#!/usr/bin/env python3
"""Read-only guard for the task-closure evidence contract (I-421).

A file closing a task must: carry checkable delivery evidence, carry
a non-executor review, split NOT TESTED into BLOCKED and
NOT DONE YET, never close twice, and carry no literal secret.

Exit 0 clean, 1 violations, 2 missing/empty/non-UTF-8 input
(fail closed; 2 beats 1 in a batch). JSON output, codes only;
secret values are never echoed.
"""
import json
import re
import sys
from pathlib import Path

TOPIC = re.compile(
    r"task\s+closure|close[sd]?\s+(?:the\s+)?task|إغلاق\s+(?:ال)?مهمة", re.I)
EVIDENCE = re.compile(r"evidence:[ \t]*\S|دليل\s+التسليم\s*[:：][ \t]*\S", re.I)
REVIEW = re.compile(
    r"non-executor-review:[ \t]*\S|reviewer:[ \t]*\S"
    r"|مراجعة\s+غير\s+المنفذ\s*[:：][ \t]*\S", re.I)
DOUBLE = re.compile(
    r"double[-\s]clos\w*|closed\s+twice|close[sd]?\s+again"
    r"|إغلاق\s+مزدوج|أُغلقت\s+مرتين", re.I)
SECRET_LITERAL = re.compile(
    r"((?:\w+[_\-])?(?:secret|token|password|key))\s*[:=]\s*['\"]([^'\"]{4,})['\"]",
    re.I)
PLACEHOLDER = re.compile(r"^\$\{|^<|placeholder|example|changeme|redacted|xxx", re.I)


def check_text(text):
    codes = []
    if not TOPIC.search(text):
        return codes
    if not EVIDENCE.search(text):
        codes.append("CLOSURE_WITHOUT_EVIDENCE")
    if not REVIEW.search(text):
        codes.append("CLOSURE_WITHOUT_NON_EXECUTOR_REVIEW")
    if not ("NOT TESTED" in text and "BLOCKED" in text
            and "NOT DONE YET" in text):
        codes.append("NOT_TESTED_NOT_SPLIT")
    if DOUBLE.search(text):
        codes.append("DOUBLE_CLOSURE")
    for m in SECRET_LITERAL.finditer(text):
        if not PLACEHOLDER.search(m.group(2).strip()):
            codes.append("SECRET_LITERAL")
            break
    return codes


def main(argv):
    if not argv:
        print(json.dumps({"error": "usage: task_closure_evidence_guard.py <file>..."}))
        return 2
    results, worst = [], 0
    for name in argv:
        try:
            raw = Path(name).read_bytes()
            if not raw.strip():
                raise ValueError("empty")
            text = raw.decode("utf-8")
        except (OSError, ValueError, UnicodeDecodeError):
            results.append({"file": name, "codes": ["UNREADABLE_INPUT"]})
            worst = 2
            continue
        codes = check_text(text)
        results.append({"file": name, "codes": codes})
        if codes and worst == 0:
            worst = 1
    print(json.dumps({"checked": len(argv), "results": results},
                     ensure_ascii=False))
    return worst


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
