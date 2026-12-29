#!/usr/bin/env python3
"""I-527 evidence-section guard (Muse 13).

Fails closed when a delivery report has no explicit evidence section,
when an evidence section is empty / placeholder-only, or when it names
no checkable command or no result. Evidence that appears only inside a
fenced block, a blockquote, an HTML comment or an indented code block
does not count. Future / negated statements ("will run", "not run",
"سيتم تشغيل") do not count as evidence. Arabic headings and results
(الدليل / الأوامر والنتائج / خروج N) are accepted. Every evidence
section in the report is checked.
"""
import json
import re
import sys
from pathlib import Path

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
LABEL_RE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:\*\*)?\s*"
    r"(evidence|commands?\s+and\s+(?:exact\s+)?results?|الدليل|الأدلة|قسم\s+الدليل|الأوامر\s+والنتائج)"
    r"\b[^:\n]{0,60}:(?:\*\*)?\s*(.*)$",
    re.IGNORECASE,
)
EVIDENCE_WORD_RE = re.compile(
    r"evidence|commands?\s+and\s+(?:exact\s+)?results?|الدليل|الأدلة|الأوامر\s+والنتائج",
    re.IGNORECASE,
)
NOT_TESTED_RE = re.compile(r"not\s+tested|غير\s+المختبر|ما\s+لم\s+يُختبر", re.IGNORECASE)
COMMAND_WORDS = (
    "python3", "python", "pytest", "sha256sum", "shasum", "unzip", "zip",
    "node", "npm", "npx", "bash", "sh", "make", "git", "curl", "cargo",
    "go", "dart", "flutter", "grep", "diff", "ls", "cat",
)
COMMAND_RE = re.compile(
    r"(?:^|[\s`$>(\[])(\./[\w./-]+(?:\s+\S+)?|"
    + "|".join(re.escape(w) for w in COMMAND_WORDS)
    + r")\s+(?:-\S+|[\w.-]*[/.][\w./-]*|test|status|run|build|check|verify)(?:\s+\S+)*",
    re.IGNORECASE,
)
COMMAND_LABEL_RE = re.compile(r"\b(?:command|cmd|الأمر|أمر)\s*:\s*\S+", re.IGNORECASE)
RESULT_RES = [
    re.compile(r"\bexit(?:\s+code)?\s*[:=]?\s*\d+\b", re.IGNORECASE),
    re.compile(r"خروج\s*[:=]?\s*\d+"),
    re.compile(r"\b\d+\s*/\s*\d+\b"),
    re.compile(r"\b(?:result|النتيجة|نتيجة)\s*:\s*[^\n;]*(?:\d|ok|passed|exit|خروج|نجح|ناجح)", re.IGNORECASE),
    re.compile(r"(?:→|->)\s*[^\n]*(?:\d|\[\]|ok|passed|exit|خروج|نجح|ناجح)", re.IGNORECASE),
    re.compile(r"\b(?:passed|نجح|ناجح|ناجحة)\b|\b\d+\s+tests?\b[^\n]*\bok\b", re.IGNORECASE),
]
PLACEHOLDER_RE = re.compile(
    r"\b(?:tbd|todo|pending|to\s+be\s+(?:run|done|added)|will\s+(?:run|test|add)|"
    r"not\s+(?:yet\s+)?(?:run|tested)|no\s+evidence)\b|"
    r"غير\s+محدد|سيتم|سأشغ|سوف\s+أشغ|لم\s+(?:يُشغ|يشغ|يتم)|بلا\s+دليل|لا\s+دليل",
    re.IGNORECASE,
)
FUTURE_RE = re.compile(
    r"\b(?:will|would|to\s+be\s+run|not\s+(?:yet\s+)?run|planned)\b|"
    r"سيتم|سأشغ|سوف|لم\s+(?:يُشغ|يشغ|يتم)|مخطط",
    re.IGNORECASE,
)
FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")


def visible_lines(text):
    """Yield (lineno, line) outside fences/quotes/comments/indented code."""
    in_fence = None  # (char, length)
    in_comment = False
    for i, raw in enumerate(text.splitlines(), 1):
        line = raw
        if in_comment:
            if "-->" in line:
                line = line.split("-->", 1)[1]
                in_comment = False
                if not line.strip():
                    continue
            else:
                continue
        while "<!--" in line:
            before, rest = line.split("<!--", 1)
            if "-->" in rest:
                line = before + rest.split("-->", 1)[1]
            else:
                line = before
                in_comment = True
                break
        fence = FENCE_RE.match(line)
        if in_fence:
            if fence and fence.group(1)[0] == in_fence[0] and len(fence.group(1)) >= in_fence[1]:
                in_fence = None
            continue
        if fence:
            in_fence = (fence.group(1)[0], len(fence.group(1)))
            continue
        if re.match(r"^\s{0,3}>", line):
            continue
        if re.match(r"^(?: {4}|\t)\S", line):
            continue
        yield i, line


def evidence_sections(text):
    """Return list of sections; each is a list of visible content lines."""
    sections = []
    current = None
    current_level = None
    for _lineno, line in visible_lines(text):
        heading = HEADING_RE.match(line)
        if heading:
            level, title = len(heading.group(1)), heading.group(2)
            if EVIDENCE_WORD_RE.search(title) and not NOT_TESTED_RE.search(title):
                current = []
                current_level = level
                sections.append(current)
                continue
            if current is not None and level <= (current_level or 6):
                current = None
                current_level = None
            elif current is not None:
                current.append(line)
            continue
        label = LABEL_RE.match(line)
        if label and not NOT_TESTED_RE.search(line):
            current = []
            current_level = 7  # label section ends at any heading / NOT TESTED
            sections.append(current)
            if label.group(2).strip():
                current.append(label.group(2))
            continue
        if current is not None and NOT_TESTED_RE.match(line.strip().lstrip("-*# ")):
            current = None
            current_level = None
            continue
        if current is not None:
            current.append(line)
    return sections


def check(text):
    findings = []
    sections = evidence_sections(text)
    if not sections:
        return [{"code": "MISSING_EVIDENCE_SECTION"}]
    for idx, lines in enumerate(sections):
        body = [ln for ln in lines if ln.strip()]
        if not body:
            findings.append({"code": "EMPTY_EVIDENCE_SECTION", "section": idx})
            findings.append({"code": "MISSING_COMMAND", "section": idx})
            findings.append({"code": "MISSING_RESULT", "section": idx})
            continue
        real = [ln for ln in body if not FUTURE_RE.search(ln)]
        joined = "\n".join(real)
        has_command = bool(COMMAND_RE.search(joined) or COMMAND_LABEL_RE.search(joined))
        has_result = any(r.search(joined) for r in RESULT_RES)
        if PLACEHOLDER_RE.search("\n".join(body)) and not (has_command and has_result):
            findings.append({"code": "PLACEHOLDER_EVIDENCE", "section": idx})
        if not has_command:
            findings.append({"code": "MISSING_COMMAND", "section": idx})
        if not has_result:
            findings.append({"code": "MISSING_RESULT", "section": idx})
    return findings


def main(argv):
    if len(argv) != 2:
        print(json.dumps([{"code": "USAGE"}]))
        return 2
    try:
        text = Path(argv[1]).read_text(encoding="utf-8")
    except OSError:
        print(json.dumps([{"code": "UNREADABLE"}]))
        return 2
    findings = check(text)
    print(json.dumps(findings, ensure_ascii=False))
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
