#!/usr/bin/env python3
"""I-518 duplicate-registration guard (read-only, fail-closed).

A *registration statement* is a visible statement that registers a judgment
or a delivery (Arabic: تسجيل/سجلت/سجل/سجلوا/مسجل with حكم/تسليم; English:
registration/registered/recorded with judgment/verdict/delivery).
Each registration statement must name a task id (I-<n>) and a seq.
The same (task, seq) pair registered twice in one text is a duplicate.

Exit codes: 0 clean, 1 findings, 2 unreadable/missing/no input (no traceback).
Negation/future scope is clause-local: a negated or future clause
never hides a later real registration in the same sentence.
Hidden text does not count: fenced code, inline code, blockquotes and
HTML comments are stripped before scanning. Negated or future registrations
(لم يسجل / غير مسجل / سيتم تسجيل / not registered) are not registrations.
"""
import re
import sys
import unicodedata

DIGITS = {}
for i in range(10):
    DIGITS[chr(0x0660 + i)] = str(i)   # Arabic-Indic
    DIGITS[chr(0x06F0 + i)] = str(i)   # Eastern Arabic
    DIGITS[chr(0xFF10 + i)] = str(i)   # fullwidth

STRIP_CHARS = dict.fromkeys(
    [0x200B, 0x200C, 0x200D, 0x200E, 0x200F, 0xFEFF, 0x0640, 0x00AD]
    + list(range(0x202A, 0x202F)) + list(range(0x2066, 0x206A))
    + list(range(0x064B, 0x0653)) + [0x0670], None)

REG_AR = (r"(?:سجلت|سجلنا|سجلوا|سجل(?![\u0600-\u06FF])|مسجل|مسجلة|يسجل|تم\s+تسجيل"
          r"|تسجيل\s+(?:حكم|تسليم|إعادة|اعادة))")
REG_EN = r"(?:registration|registered|registering|recorded|recording)"
KIND_AR = r"(?:حكم|أحكام|احكام|تسليم|إعادة\s+فحص|اعادة\s+فحص)"
KIND_EN = r"(?:judgment|judgement|verdict|delivery|delivered|recheck)"
REG_RE = re.compile(REG_AR + r"|\b" + REG_EN + r"\b", re.IGNORECASE)
KIND_RE = re.compile(KIND_AR + r"|\b" + KIND_EN + r"\b", re.IGNORECASE)
TASK_RE = re.compile(r"(?<![A-Za-z0-9])[Ii]\s*[-–—_]\s*(\d{1,6})(?![0-9])")
SEQ_RE = re.compile(r"(?:\bseq\b|تسلسل)\s*[:#]?\s*(\d{1,9})", re.IGNORECASE)
NEG_RE = re.compile(
    r"(?:لم|لن|لا|غير|بدون|بلا|ليس|ما)\s*(?:يتم\s+)?" + REG_AR
    + r"|" + REG_AR + r"\s*(?:غير|لم|لا)\b"
    + r"|\b(?:not|never|no|without)\s+(?:yet\s+)?" + REG_EN + r"\b",
    re.IGNORECASE)
FUTURE_RE = re.compile(
    r"(?:سيتم|سوف|سيسجل|سيُسجل|سأسجل|ساسجل)\s*(?:تسجيل)?"
    + r"|\bwill\s+(?:be\s+)?" + REG_EN + r"\b|\bto\s+be\s+" + REG_EN + r"\b",
    re.IGNORECASE)


def normalize(text):
    text = unicodedata.normalize("NFKC", text)
    text = text.translate(STRIP_CHARS)
    return "".join(DIGITS.get(c, c) for c in text)


def visible(text):
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"~~~.*?~~~", " ", text, flags=re.S)
    text = re.sub(r"`[^`\n]*`", " ", text)
    lines = [ln for ln in text.splitlines()
             if not ln.lstrip().startswith(">")]
    return "\n".join(lines)


def statements(text):
    out = []
    for line in text.splitlines():
        line = re.sub(r"^\s*(?:[-*+•]|\d+[.)])\s+", "", line)
        for part in re.split(
                r"[.;؛؟?]\s+|(?<!seq):\s+"
                r"|[،,]\s*(?=لكن\b|و?(?:سجلت|سجلنا|سجلوا|سجل(?![\u0600-\u06FF])|مسجل|تم\s+تسجيل|تسجيل\s+(?:حكم|تسليم)))"
                r"|\s+لكن\s+"
                r"|(?<=\s)و(?=(?:سجلت|سجلنا|سجلوا|سجل(?![\u0600-\u06FF])|مسجل|تم\s+تسجيل)\b)"
                r"|[،,]\s*(?=but\b|and\s+(?:registered|recorded)\b)"
                r"|\s+but\s+(?=(?:registered|recorded)\b)"
                r"|[،,]?\s*ثم\s+(?=و?(?:سجلت|سجلنا|سجلوا|سجل(?![\u0600-\u06FF])|مسجل|تم\s+تسجيل|تسجيل\s+(?:حكم|تسليم)))"
                r"|,?\s+then\s+(?=(?:registered|recorded|registration)\b)",
                line, flags=re.IGNORECASE):
            part = part.strip(" \t-–—:،,")
            if part:
                out.append(part)
    return out


def check(text):
    findings = []
    seen = {}
    for stmt in statements(visible(normalize(text))):
        if not (REG_RE.search(stmt) and KIND_RE.search(stmt)):
            continue
        if NEG_RE.search(stmt) or FUTURE_RE.search(stmt):
            continue
        if stmt.lstrip().startswith("هل "):
            continue
        tasks = [int(m.group(1)) for m in TASK_RE.finditer(stmt)
                 if int(m.group(1)) != 0]  # I-00 is the merge gate, not a task
        seqs = [int(m.group(1)) for m in SEQ_RE.finditer(stmt)]
        if not tasks:
            findings.append(("MISSING_TASK", stmt))
        if not seqs:
            findings.append(("MISSING_SEQ", stmt))
        if len(tasks) > len(seqs) and seqs:
            findings.append(("MISSING_SEQ", stmt))
        if len(seqs) > len(tasks) and tasks:
            findings.append(("MISSING_TASK", stmt))
        for task, seq in zip(tasks, seqs):
            key = (task, seq)
            if key in seen:
                findings.append(
                    ("DUPLICATE_REGISTRATION I-%d seq %d" % key, stmt))
            else:
                seen[key] = stmt
    return findings


def main(argv):
    if len(argv) < 2:
        print("usage: duplicate_registration_guard.py <file> [file...]",
              file=sys.stderr)
        return 2
    status = 0
    for path in argv[1:]:
        try:
            with open(path, "rb") as fh:
                text = fh.read().decode("utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            print("%s: UNREADABLE (%s)" % (path, exc.__class__.__name__))
            status = 2
            continue
        findings = check(text)
        for code, stmt in findings:
            print("%s: %s: %s" % (path, code, stmt[:160]))
            if status == 0:
                status = 1
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv))
