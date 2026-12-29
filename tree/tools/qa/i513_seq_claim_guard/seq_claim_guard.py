#!/usr/bin/env python3
"""I-513: reject a read-up-to seq claim that exceeds the last seq
declared in the same message, or that regresses below an earlier
read claim in the same text. A consistent sequence passes.

Scope (staging/muse16/i513-seq-claim-guard/ only).

Visible claims recognised (Arabic and English pulse wording):
  declared last seq : lastSeq N, last/latest/final seq N,
                      آخر seq N, آخر تسلسل N, آخر seq معلن N
  read-up-to claim  : قرأت حتى seq N, حتى seq N, آخر seq مقروء N,
                      lastReadSeq N, last read seq N,
                      read up to/through/until/to seq N, up to seq N,
                      caught up to seq N, through seq N
Numbers may use ASCII, Arabic-Indic (U+0660..U+0669) or Extended
Arabic-Indic (U+06F0..U+06F9) digits, with correctly grouped
thousands separators (`,` or U+066C). A malformed number in a claim
(zero, leading zero, sign, decimal, glued letter, bad grouping)
fails closed as SEQ_CLAIM_INVALID.

Rules:
  - ceiling = highest declared last seq in the text (a declaration
    may follow the claim, e.g. a parenthetical lastSeq); any read
    claim above it -> SEQ_CLAIM_EXCEEDS_LAST read=<n> last=<n>
  - read claims in text order must not decrease; equal or rising
    is consistent, a drop -> SEQ_CLAIM_REGRESSION previous=<n>
    current=<n>
  - no declared last seq: only the regression rule applies;
    no read claim at all is vacuously consistent.
  - a negated claim in its own clause (لم أقرأ حتى seq N,
    not read up to seq N) is not a claim.
  - claims hidden in a closed code fence, a blockquote, inline
    code or a closed HTML comment do not count either way. An
    unclosed fence or HTML comment hides nothing after it
    (fail closed: the following text stays visible).

Outcomes:
  OK seq_claim                                   (exit 0)
  SEQ_CLAIM_EXCEEDS_LAST read=<n> last=<n> line=<n>   (exit 1)
  SEQ_CLAIM_REGRESSION previous=<n> current=<n> line=<n> (exit 1)
  SEQ_CLAIM_INVALID token=<tok> line=<n>         (exit 1)
Unreadable or non-UTF-8 input, or bad usage, exits 2, no traceback.
Read-only, stdlib only.
"""
import re
import sys
from pathlib import Path

ZERO_WIDTH = "​‌‍﻿"
DIGITS = "0-9٠-٩۰-۹"
NUM = r"[+\-]?(?:[" + DIGITS + r"][" + DIGITS + r",٬.]*[A-Za-z]?|[" + DIGITS + r"]+)"
SEP = r"[ \t]*(?:[:=#][ \t]*)?"
SEQ = r"(?:seq|التسلسل|تسلسل)"
DECLARED = (
    r"(?:(?i:lastSeq|last[ \t]+seq|latest[ \t]+seq|final[ \t]+seq)"
    r"|آخر[ \t]+seq(?:[ \t]+معلن)?|آخر[ \t]+(?:رقم[ \t]+)?(?:ال)?تسلسل(?:[ \t]+المعلن)?)"
)
READ = (
    r"(?:(?i:lastReadSeq|last[ \t]+read[ \t]+seq)"
    r"|(?i:read[ \t]+(?:up[ \t]+to|through|until|to)|caught[ \t]+up[ \t]+to|up[ \t]+to|through)"
    r"[ \t]+" + SEQ +
    r"|آخر[ \t]+seq[ \t]+مقروء|آخر[ \t]+مقروء[ \t]+seq"
    r"|(?:قرأت|قراءتي|المقروء|استلمت|استلم|الواصل)?[ \t]*حتى[ \t]+" + SEQ + r")"
)
CLAIM = re.compile(
    r"(?<![A-Za-z0-9_])(?P<kind_decl>" + DECLARED + r")(?![A-Za-z_])" + SEP + r"(?P<num_decl>" + NUM + r")"
    r"|(?<![A-Za-z0-9_])(?P<kind_read>" + READ + r")(?![A-Za-z_])" + SEP + r"(?P<num_read>" + NUM + r")"
)
NEGATION = re.compile(
    r"(?i)(?<![A-Za-z])(?:no|not|never|without)(?![A-Za-z])"
    r"|(?<![؀-ۿ])(?:لم|لن|لا|ما|بلا|دون|ليس|ليست)(?![؀-ۿ])"
)
CLAUSE_SPLIT = re.compile(r"[,،;؛.\n]")


def normalize_digits(s):
    out = []
    for ch in s:
        o = ord(ch)
        if 0x660 <= o <= 0x669:
            out.append(str(o - 0x660))
        elif 0x6F0 <= o <= 0x6F9:
            out.append(str(o - 0x6F0))
        else:
            out.append(ch)
    return "".join(out)


def valid_number(tok):
    """Return int value if tok is a well-shaped positive seq number."""
    t = normalize_digits(tok).replace("٬", ",")
    if t.endswith(".") and t.count(".") == 1 and "," not in t:
        t = t[:-1]  # sentence-ending period is punctuation
    if t.endswith(","):
        t = t[:-1]  # clause comma after the number is punctuation
    if not t or t[0] in "+-":
        return None
    if any(not (c.isdigit() or c == ",") for c in t):
        return None
    if "," in t:
        parts = t.split(",")
        if not (1 <= len(parts[0]) <= 3) or any(len(p) != 3 for p in parts[1:]):
            return None
        t = "".join(parts)
    if len(t) > 1 and t[0] == "0":
        return None
    value = int(t)
    return value if value > 0 else None


def visible_lines(text):
    """Blank closed code fences and blockquotes; strip inline code
    and closed HTML comments. Unclosed fence/comment hides nothing."""
    raw_lines = text.splitlines()
    # pair up fence lines; an unpaired last fence hides nothing
    fence_idx = [i for i, l in enumerate(raw_lines)
                 if l.lstrip().startswith(("```", "~~~"))]
    hidden = set()
    for a, b in zip(fence_idx[0::2], fence_idx[1::2]):
        hidden.update(range(a, b + 1))
    if len(fence_idx) % 2 == 1:
        hidden.add(fence_idx[-1])
    lines = []
    for i, raw in enumerate(raw_lines):
        line = raw
        for zw in ZERO_WIDTH:
            line = line.replace(zw, "")
        if i in hidden or line.lstrip().startswith(">"):
            lines.append("")
            continue
        line = re.sub(r"<!--.*?-->", "", line)  # closed comments only
        line = re.sub(r"`[^`]*`", "", line)    # inline code
        lines.append(line)
    # multi-line closed HTML comments: strip across the joined text,
    # preserving line count; unclosed opener stays visible
    joined = "\n".join(lines)
    joined = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"),
                    joined, flags=re.S)
    return joined.split("\n")


def check(text):
    """Return list of problem strings; empty means OK."""
    problems = []
    declared = []
    reads = []  # (value, lineno) in text order
    for lineno, line in enumerate(visible_lines(text), 1):
        for m in CLAIM.finditer(line):
            clause_start = 0
            for cm in CLAUSE_SPLIT.finditer(line, 0, m.start()):
                clause_start = cm.end()
            if NEGATION.search(line[max(clause_start, m.start() - 30):m.start()]):
                continue
            tok = m.group("num_decl") or m.group("num_read")
            value = valid_number(tok)
            if value is None:
                problems.append(f"SEQ_CLAIM_INVALID token={tok} line={lineno}")
                continue
            if m.group("kind_decl"):
                declared.append(value)
            else:
                reads.append((value, lineno))
    ceiling = max(declared) if declared else None
    previous = None
    for value, lineno in reads:
        if ceiling is not None and value > ceiling:
            problems.append(
                f"SEQ_CLAIM_EXCEEDS_LAST read={value} last={ceiling} line={lineno}")
        if previous is not None and value < previous:
            problems.append(
                f"SEQ_CLAIM_REGRESSION previous={previous} current={value} line={lineno}")
        previous = value
    return problems


def main(argv):
    if len(argv) != 2:
        print("usage: seq_claim_guard.py <report.md>", file=sys.stderr)
        return 2
    try:
        text = Path(argv[1]).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ERROR unreadable input: {exc.__class__.__name__}", file=sys.stderr)
        return 2
    problems = check(text)
    if not problems:
        print("OK seq_claim")
        return 0
    for problem in problems:
        print(problem)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
