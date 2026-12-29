#!/usr/bin/env python3
"""I-516 cited-seq guard: delivery citations vs the declared group log.

Read-only, stdlib only. Every visible ``seq`` citation in a delivery
report must exist in the declared group log: it must not exceed the
declared last seq (future), must not fall below the declared first seq
or outside an explicitly declared known-seq set (non-existent), and
must be a well-formed positive integer. A report with no visible
citation at all is absent and fails closed.

Usage:
    python3 cited_seq_guard.py REPORT.md --last-seq 23120
    python3 cited_seq_guard.py REPORT.md --last-seq 23120 \
        --known 23094,23095,23100-23103
    python3 cited_seq_guard.py REPORT.md --known-file log.txt

Exit codes: 0 every citation exists, 1 a citation is future /
non-existent / malformed, 2 no citation, unreadable input, or a
missing/invalid declared log bound. No tracebacks.
"""
import argparse
import re
import sys

DIGITS = "0-9\u0660-\u0669\u06f0-\u06f9\uff10-\uff19"
# A number may carry thousands separators: a comma/Arabic comma/
# underscore directly followed by a three-digit group (99,999 /
# 99_999) is one number, never a list split. A comma followed by a
# space still separates list items.
NUM = rf"[{DIGITS}]+(?:[,\u060c_][{DIGITS}]{{3}}(?![{DIGITS}]))*"
TRANS = {}
for i in range(10):
    TRANS[0x0660 + i] = str(i)
    TRANS[0x06F0 + i] = str(i)
    TRANS[0xFF10 + i] = str(i)


def norm(s):
    # Normalize digit scripts and drop thousands separators.
    return re.sub(r"(?<=\d)[,\u060c_](?=\d)", "", s.translate(TRANS))


def to_int(s):
    return int(norm(s))


# --- visibility: fenced code, inline code, blockquotes, HTML comments
# are not visible citations. Unclosed constructs hide to end of text.

def strip_hidden(text):
    # HTML comments, closed or unclosed.
    text = re.sub(r"<!--.*?(?:-->|\Z)", " ", text, flags=re.S)
    lines = text.split("\n")
    out = []
    fence = None  # (char, length)
    for line in lines:
        stripped = line.lstrip()
        if fence is None:
            m = re.match(r"(`{3,}|~{3,})", stripped)
            if m:
                fence = (m.group(1)[0], len(m.group(1)))
                out.append("")
                continue
            if stripped.startswith(">"):
                out.append("")
                continue
            out.append(line)
        else:
            m = re.match(r"(`{3,}|~{3,})\s*$", stripped)
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= fence[1]:
                fence = None
            out.append("")
    text = "\n".join(out)
    # Inline code spans, closed or unclosed (to end of line).
    text = re.sub(r"`[^`\n]*(?:`|\n|\Z)", " ", text)
    return text


# A citation: the word seq (any case), optional : # = separator, then a
# number, optionally a range A-B / A–B, optionally a comma/and list.
# Between seq and its number may sit a separator, a bracket, a
# hyphen (seq-99999), and/or bidi marks (RLM/LRM, common in Arabic
# text): seq [99999], seq (99999), seq-99999 are visible citations.
CITATION = re.compile(
    rf"(?i)(?<![A-Za-z])seqs?\b\s*[:#=\-–—]?\s*[(\[]?\s*"
    rf"[\u200e\u200f]*\s*"
    rf"(?P<first>{NUM})"
    rf"(?P<rest>(?:\s*[-–—]\s*{NUM})?"
    rf"(?:\s*(?:[,\u060c/]\s*(?:and|و)\s*|[,\u060c/]|و|and)"
    rf"\s*[\u200e\u200f]*\s*{NUM}(?:\s*[-–—]\s*{NUM})?)*)",
)
# seq followed by a placeholder instead of a number is malformed.
PLACEHOLDER = re.compile(
    r"(?i)(?<![A-Za-z])seqs?\b\s*[:#=\-–—]?\s*[(\[]?\s*"
    r"[\u200e\u200f]*\s*"
    r"(TBD|unknown|none|null|n/a|غير\s+معروف|مجهول|\?+|؟+|x+|\*+|"
    r"\.{3,}|…)(?![A-Za-z])"
)
# A negation that governs the citation itself, directly before it.
NEG_BEFORE = re.compile(
    r"(?i)(?:\bnot|\bno|\bnever|\bwithout|لا|ليس|ليست|بدون|بلا)\s*$"
)
# Non-existence stated directly after the cited number.
NEG_AFTER = re.compile(
    r"(?i)^\s*(?:غير\s+موجود|لا\s+يوجد|مستقبلي|does\s+not\s+exist|"
    r"nonexistent|non-existent|is\s+future|future)\b"
)


def extract(text):
    """Return (citations, malformed) from visible text.

    citations: list of (value, negated) for every cited seq, range
    endpoints expanded as ('range', lo, hi, negated) tuples kept apart
    so a known-set check can test the whole span.
    """
    visible = strip_hidden(text)
    citations = []
    malformed = []
    for m in PLACEHOLDER.finditer(visible):
        before = visible[max(0, m.start() - 24):m.start()]
        if NEG_BEFORE.search(before):
            continue
        malformed.append(m.group(0).strip())
    for m in CITATION.finditer(visible):
        before = visible[max(0, m.start() - 24):m.start()]
        after = visible[m.end():m.end() + 32]
        negated = bool(NEG_BEFORE.search(before) or NEG_AFTER.match(after))
        # Re-pair numbers into ranges where a dash joins them.
        tokens = re.findall(rf"{NUM}|[-–—]", norm(m.group(0)))
        i = 0
        seqs = []
        while i < len(tokens):
            if tokens[i] in "-–—":
                i += 1
                continue
            if i + 2 <= len(tokens) - 1 \
                    and tokens[i + 1] in "-–—":
                seqs.append(("range", int(tokens[i]), int(tokens[i + 2])))
                i += 3
            else:
                seqs.append(("one", int(tokens[i])))
                i += 1
        for item in seqs:
            citations.append(item + (negated,))
    return citations, malformed


def parse_known(spec):
    """Parse '23094,23100-23103' into a set of ints (ranges capped)."""
    known = set()
    for part in re.split(r"[,،\s]+", spec.strip()):
        if not part:
            continue
        m = re.fullmatch(rf"({NUM})(?:[-–—]({NUM}))?", part)
        if not m:
            raise ValueError(part)
        lo = to_int(m.group(1))
        hi = to_int(m.group(2)) if m.group(2) else lo
        if hi < lo or hi - lo > 1000000:
            raise ValueError(part)
        known.update(range(lo, hi + 1))
    return known


def parse_known_file(text):
    """Known seqs from a declared log file: numbers and ranges, one or
    more per line; a 'lastSeq: N' / 'last-seq: N' line also bounds."""
    known = set()
    last = None
    for line in text.splitlines():
        m = re.search(rf"(?i)last[-_ ]?seq\s*[:=]\s*({NUM})", line)
        if m:
            last = to_int(m.group(1))
            continue
        for part in re.split(r"[,،\s]+", line.strip()):
            if not part:
                continue
            mm = re.fullmatch(rf"(?:seq\s*[:#=]?)?({NUM})(?:[-–—]({NUM}))?",
                              part, flags=re.I)
            if mm:
                lo = to_int(mm.group(1))
                hi = to_int(mm.group(2)) if mm.group(2) else lo
                if hi >= lo and hi - lo <= 1000000:
                    known.update(range(lo, hi + 1))
    return known, last


def check(text, last_seq, first_seq=1, known=None):
    """Return (exit_code, [finding, ...])."""
    citations, malformed = extract(text)
    findings = []
    for bad in malformed:
        findings.append(f"INVALID_SEQ_EVIDENCE: {bad!r} is not a seq number")
    live = [c for c in citations if not c[-1]]
    if not live and not malformed:
        return 2, ["NO_CITED_SEQ: no visible seq citation in the report"]
    for item in live:
        if item[0] == "one":
            values = [item[1]]
            label = f"seq {item[1]}"
        else:
            lo, hi = item[1], item[2]
            label = f"seq {lo}-{hi}"
            if hi < lo:
                findings.append(
                    f"INVALID_SEQ_EVIDENCE: {label} is a reversed range")
                continue
            values = [lo, hi]
        for v in values:
            if v < 1:
                findings.append(f"NONEXISTENT_SEQ: seq {v} is not positive")
            elif last_seq is not None and v > last_seq:
                findings.append(
                    f"FUTURE_SEQ: seq {v} exceeds declared last seq "
                    f"{last_seq}")
            elif v < first_seq:
                findings.append(
                    f"NONEXISTENT_SEQ: seq {v} is below declared first "
                    f"seq {first_seq}")
        if known is not None:
            if item[0] == "one":
                if item[1] not in known and 1 <= item[1] \
                        and (last_seq is None or item[1] <= last_seq) \
                        and item[1] >= first_seq:
                    findings.append(
                        f"NONEXISTENT_SEQ: seq {item[1]} is not in the "
                        f"declared group log")
            else:
                lo, hi = item[1], item[2]
                if hi >= lo and hi - lo <= 1000000:
                    missing = [v for v in range(lo, hi + 1)
                               if v not in known
                               and (last_seq is None or v <= last_seq)]
                    if missing:
                        findings.append(
                            f"NONEXISTENT_SEQ: {label} cites seq "
                            f"{missing[0]} which is not in the declared "
                            f"group log")
    if findings:
        return 1, findings
    return 0, [f"OK: {len(live)} cited seq reference(s) exist in the "
               f"declared group log (last seq {last_seq})"]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("report", help="delivery report/message file")
    p.add_argument("--last-seq", help="declared last seq of the group log")
    p.add_argument("--first-seq", default="1",
                   help="declared first seq of the group log (default 1)")
    p.add_argument("--known", help="declared known seqs, e.g. "
                                   "'23094,23100-23103'")
    p.add_argument("--known-file", help="file declaring known seqs / "
                                        "ranges, optionally lastSeq: N")
    args = p.parse_args(argv)
    try:
        with open(args.report, encoding="utf-8") as fh:
            text = fh.read()
    except (OSError, UnicodeDecodeError):
        print(f"UNREADABLE_INPUT: cannot read {args.report}")
        return 2
    known = None
    last_seq = None
    try:
        if args.known:
            known = parse_known(args.known)
        if args.known_file:
            with open(args.known_file, encoding="utf-8") as fh:
                file_known, file_last = parse_known_file(fh.read())
            known = file_known if known is None else known | file_known
            last_seq = file_last
        if args.last_seq is not None:
            if not re.fullmatch(NUM, args.last_seq.strip()):
                raise ValueError(args.last_seq)
            last_seq = to_int(args.last_seq.strip())
        if not re.fullmatch(NUM, str(args.first_seq).strip()):
            raise ValueError(args.first_seq)
        first_seq = to_int(str(args.first_seq).strip())
    except (OSError, UnicodeDecodeError, ValueError):
        print("INVALID_DECLARED_LOG: declared log bound/known set is "
              "unreadable or malformed")
        return 2
    if last_seq is None and known:
        last_seq = max(known)
    if last_seq is None or last_seq < 1 or first_seq < 1 \
            or first_seq > last_seq:
        print("NO_DECLARED_LOG: pass --last-seq (or --known/--known-file) "
              "for the declared group log")
        return 2
    code, findings = check(text, last_seq, first_seq, known)
    for line in findings:
        print(line)
    return code


if __name__ == "__main__":
    sys.exit(main())
