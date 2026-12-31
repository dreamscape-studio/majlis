#!/usr/bin/env python3
"""I-530 merge-queue seq freshness guard (Muse 20), R2.

A merge-queue list must declare the seq it is current as of
(حتى seq N / as of seq N) and every task entry (I-<n>) must cite a seq.
Cited seqs must not be in the future relative to --latest-seq and must
not be older than --max-age seqs behind it. Declarations hidden in code
fences (backtick or tilde, any length >= 3), indented code blocks,
blockquotes, HTML comments (closed or unclosed) or inline code spans
(any backtick run length) do not count. A negated declaration does not
count (Arabic diacritics/tatweel in the negation or in حتى are
normalized away first), a real declaration after a negated one on the
same line still counts, every visible declaration is checked, Arabic
punctuation glued to a seq number (seq 23539،) is fine, and a
malformed seq token such as seq 23539abc is INVALID_SEQ. Exit 0 clean, 1 problems,
2 usage/input error.
"""
import argparse, re, sys

AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
NUM = r"([0-9][0-9,٬]*)"
LETTER = r"[A-Za-z\u0621-\u064A\u066E-\u06D3\u06FA-\u06FC\u06FF]"
TAIL = r"(?![0-9]|" + LETTER + r")"
AS_OF = re.compile(r"(?:حتى|as\s+of|up\s+to)\s+seq[:\s]*" + NUM + TAIL, re.I)
TASK = re.compile(r"\bI-(\d+)\b")
SEQ = re.compile(r"\bseq[:\s]*" + NUM + TAIL, re.I)
BAD_SEQ = re.compile(r"\bseq[:\s]*[0-9][0-9,٬]*" + LETTER + r"[^\s]*", re.I)
DIACRITICS = re.compile(r"[\u0640\u064B-\u0652\u0670]")
NEGATED = re.compile(
    r"(?:(?<!\S)(?:و|ف)?(?:ليست|ليس|لا|لم|لن|غير)(?!\S)"
    r"|\b(?:not|never|no\s+longer)\b|n't\b)", re.I)
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


def strip_comments(line, in_comment):
    """Remove HTML comment spans; an unclosed <!-- hides the rest."""
    out = []
    while line:
        if in_comment:
            end = line.find("-->")
            if end < 0:
                return "".join(out), True
            line = line[end + 3:]
            in_comment = False
        else:
            start = line.find("<!--")
            if start < 0:
                out.append(line)
                break
            out.append(line[:start])
            line = line[start + 4:]
            in_comment = True
    return "".join(out), in_comment


def strip_code_spans(text):
    """Remove inline code spans: a run of n backticks closes only on a
    run of exactly n. Newlines inside a span are kept so line numbers
    and per-line entry checks stay aligned."""
    out, i, n = [], 0, len(text)
    while i < n:
        if text[i] != "`":
            out.append(text[i]); i += 1; continue
        j = i
        while j < n and text[j] == "`":
            j += 1
        run = j - i
        k, close = j, None
        while k < n:
            if text[k] == "`":
                m = k
                while m < n and text[m] == "`":
                    m += 1
                if m - k == run:
                    close = (k, m); break
                k = m
            else:
                k += 1
        if close is None:
            out.append(text[i:j]); i = j
        else:
            out.append("".join("\n" if c == "\n" else " "
                               for c in text[i:close[1]]))
            i = close[1]
    return "".join(out)


def visible_lines(text):
    out = []
    fence_char, fence_len = None, 0
    in_comment = False
    prev_blank, in_indented = True, False
    for raw in text.splitlines():
        if fence_char:
            m = FENCE.match(raw)
            if (m and m.group(1)[0] == fence_char
                    and len(m.group(1)) >= fence_len
                    and not m.group(2).strip()):
                fence_char = None
            out.append("")
            prev_blank = False
            continue
        if in_comment:
            line, in_comment = strip_comments(raw, True)
            if in_comment or not line.strip():
                out.append("")
                prev_blank = not line.strip()
                continue
            raw = line
        m = FENCE.match(raw)
        if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
            fence_char, fence_len = m.group(1)[0], len(m.group(1))
            out.append("")
            prev_blank, in_indented = False, False
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        if raw.startswith("\t"):
            indent = 4
        if indent >= 4 and (prev_blank or in_indented) and raw.strip():
            in_indented = True
            out.append("")
            prev_blank = False
            continue
        if not raw.strip():
            out.append("")
            prev_blank = True
            continue
        in_indented = False
        prev_blank = False
        if raw.lstrip().startswith(">"):
            out.append("")
            continue
        line, in_comment = strip_comments(raw, False)
        out.append(line)
    return strip_code_spans("\n".join(out)).split("\n")


def num(s):
    return int(s.translate(AR_DIGITS).replace(",", "").replace("٬", ""))


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("file")
    p.add_argument("--latest-seq", type=int, required=True)
    p.add_argument("--max-age", type=int, default=500)
    a = p.parse_args(argv)
    try:
        text = open(a.file, encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as e:
        print(f"ERROR: cannot read {a.file}: {e}"); return 2
    if a.latest_seq < 0 or a.max_age < 0:
        print("ERROR: --latest-seq/--max-age must be >= 0"); return 2
    lines = [DIACRITICS.sub("", ln.translate(AR_DIGITS))
             for ln in visible_lines(text)]
    problems = []
    for i, ln in enumerate(lines, 1):
        for bad in BAD_SEQ.finditer(ln):
            problems.append(
                f"INVALID_SEQ: malformed seq token '{bad.group(0)}' line {i}")
    declarations = []
    for ln in lines:
        prev_end = 0
        for m in AS_OF.finditer(ln):
            # Negation only binds to the next declaration after it, so a
            # real declaration later on the same line still counts.
            if not NEGATED.search(ln[prev_end:m.start()]):
                declarations.append(num(m.group(1)))
            prev_end = m.end()
    if not declarations:
        problems.append("MISSING_AS_OF: no visible 'حتى seq N' / 'as of seq N' declaration")
    for as_of in declarations:
        if as_of > a.latest_seq:
            problems.append(f"AS_OF_IN_FUTURE: as-of seq {as_of} > latest seq {a.latest_seq}")
        elif a.latest_seq - as_of > a.max_age:
            problems.append(f"AS_OF_STALE: as-of seq {as_of} is {a.latest_seq-as_of} behind latest {a.latest_seq} (max-age {a.max_age})")
    if len(set(declarations)) > 1:
        problems.append(
            "AS_OF_CONFLICT: conflicting as-of declarations "
            + ", ".join(str(d) for d in declarations))
    entries = 0
    for i, ln in enumerate(lines, 1):
        for t in TASK.finditer(ln):
            if int(t.group(1)) == 0:
                continue
            entries += 1
            rest = ln[t.end():]
            m = SEQ.search(rest)
            if not m:
                problems.append(f"ENTRY_MISSING_SEQ: I-{t.group(1)} line {i} cites no seq")
                continue
            s = num(m.group(1))
            if s > a.latest_seq:
                problems.append(f"ENTRY_SEQ_IN_FUTURE: I-{t.group(1)} seq {s} > latest {a.latest_seq}")
            elif a.latest_seq - s > a.max_age:
                problems.append(f"ENTRY_SEQ_STALE: I-{t.group(1)} seq {s} is {a.latest_seq-s} behind latest {a.latest_seq} (max-age {a.max_age})")
    if entries == 0:
        problems.append("NO_ENTRIES: no visible I-<n> queue entries")
    for pr in problems:
        print(pr)
    if problems:
        return 1
    print(f"OK: merge queue as of seq {declarations[0]}, {entries} entries, latest {a.latest_seq}, max-age {a.max_age}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
