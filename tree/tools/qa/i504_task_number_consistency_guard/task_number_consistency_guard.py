#!/usr/bin/env python3
"""I-504: task-number consistency in delivery reports.

Read-only guard over one or more delivery reports (checked together, so
a conflict split across files is still caught). It fails closed
(exit 1) when:
  * the same task number (I-<n>) is attributed to two different
    owners in the reports (DUPLICATE_TASK_OWNER), or
  * the same task is asserted closed more than once, or an explicit
    double-close is asserted (DOUBLE_CLOSE), or
  * a delivery report names no task number (MISSING_TASK_NUMBER), or
    a placeholder/zero task number appears (INVALID_TASK_NUMBER), or
  * no delivery marker appears at all (NO_DELIVERY).
Negated mentions ("no double closing", "بلا إغلاق مزدوج", "not closed")
do not count as closings, and a negation is confined to its own
clause: it never masks a later genuine closing assertion after a
clause break or another closing term. Owners recognised: Muse <n>,
Leader, DreamScape, unified case-insensitively (leader == Leader,
dreamscape == DreamScape, MUSE 13 == Muse 13). Arabic-Indic digits
are normalised. Unreadable, missing,
empty, or non-UTF-8 input exits 2, no traceback.
"""
import re
import sys
from pathlib import Path

DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
TASK = re.compile(r"(?<![A-Za-z0-9])I-(\d+)(?!\d)")
TASK_PLACEHOLDER = re.compile(r"(?<![A-Za-z0-9])I-(?:X+|TODO|TBD|\?+|N/?A)(?![A-Za-z0-9])", re.I)
OWNER = re.compile(r"(?i)\bMuse\s*(\d+)\b|\b(Leader|DreamScape)\b")
MARKER = re.compile(r"تسليم|إعادة تسليم|(?i:\bdelivery\b|\bredelivery\b)")
CLOSE = re.compile(
    r"(?i)\b(?:closed|closes|closing completed|closure)\b"
    r"|أُغلق(?:ت)?|أغلق(?:ت)?|مغلق(?:ة)?|إغلاق(?:ها|ه)?(?!\s+ذاتي)")
DOUBLE_CLOSE = re.compile(r"(?i)\bdouble[-\s]?clos\w*\b|إغلاق\s+مزدوج|أُغلق(?:ت)?\s+مرتين|closed\s+twice")
NEGATION = re.compile(
    r"(?i)\b(?:no|not|never|without)\b"
    r"|(?:^|[\s\"'(/«])(?:بلا|لا|لم|ليس|ليست|دون)(?=\s|$)")
CLAUSE_BREAK = re.compile(r"[,،؛;]")


def owners_in(seg):
    out = []
    for m in OWNER.finditer(seg):
        if m.group(1):
            name = "Muse " + str(int(m.group(1)))
        else:
            # Canonical case: leader/LEADER and dreamscape/DREAMSCAPE
            # are the same owner as Leader / DreamScape.
            name = "Leader" if m.group(2).lower() == "leader" else "DreamScape"
        out.append((m.start(), name))
    return out


def segments(text):
    # Clauses: lines, then sentence/clause punctuation. Commas are not
    # separators: Arabic delivery lines list owners with commas.
    for line in text.splitlines():
        for seg in re.split(r"[.;؛]", line):
            if seg.strip():
                yield seg


def negated(seg, start):
    # A negation covers only the first closing term in its own
    # clause, within two intervening words. A clause break (comma
    # included) or an earlier closing term between the negation and
    # this hit means the negation was spent elsewhere and must not
    # mask this genuine assertion.
    prefix = seg[max(0, start - 40):start]
    hits = list(NEGATION.finditer(prefix))
    if not hits:
        return False
    between = prefix[hits[-1].end():]
    if CLAUSE_BREAK.search(between):
        return False
    if CLOSE.search(between) or DOUBLE_CLOSE.search(between):
        return False
    return len(between.split()) <= 2


def check(texts):
    codes = []
    joined = "\n".join(texts).translate(DIGITS)
    if not MARKER.search(joined):
        return ["NO_DELIVERY"]
    if TASK_PLACEHOLDER.search(joined):
        codes.append("INVALID_TASK_NUMBER")
    task_owners = {}
    closings = {}
    seen_task = False
    for seg in segments(joined):
        tasks = [(m.start(), int(m.group(1))) for m in TASK.finditer(seg)
                 if m.group(1) != "00"]  # gate I-00 is not a task
        if not tasks:
            # An explicit double-close with no task in its clause still
            # counts against the report as a whole.
            for m in DOUBLE_CLOSE.finditer(seg):
                if not negated(seg, m.start()):
                    codes.append("DOUBLE_CLOSE")
            continue
        seen_task = True
        for _, num in tasks:
            if num == 0:
                codes.append("INVALID_TASK_NUMBER")
        owners = owners_in(seg)
        for pos, num in tasks:
            if owners:
                # Attribute to the nearest owner mention in the clause.
                _, name = min(owners, key=lambda o: abs(o[0] - pos))
                task_owners.setdefault(num, set()).add(name)
        close_hits = [m for m in CLOSE.finditer(seg)
                      if not negated(seg, m.start())]
        double_hits = [m for m in DOUBLE_CLOSE.finditer(seg)
                       if not negated(seg, m.start())]
        if double_hits:
            codes.append("DOUBLE_CLOSE")
        elif close_hits:
            # One closing assertion per clause per task; two closing
            # verbs for one task in a clause count as two.
            for _, num in tasks:
                closings[num] = closings.get(num, 0) + max(1, len(close_hits) if len(tasks) == 1 else 1)
    if not seen_task and "INVALID_TASK_NUMBER" not in codes:
        codes.append("MISSING_TASK_NUMBER")
    if any(len(v) > 1 for v in task_owners.values()):
        codes.append("DUPLICATE_TASK_OWNER")
    if any(v > 1 for v in closings.values()):
        codes.append("DOUBLE_CLOSE")
    seen, out = set(), []
    for c in codes:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out


def main(argv):
    if not argv:
        print("ERROR: no input files", file=sys.stderr)
        return 2
    texts = []
    for name in argv:
        path = Path(name)
        try:
            raw = path.read_bytes()
        except OSError:
            print(f"{name}: ERROR unreadable", file=sys.stderr)
            return 2
        if not raw.strip():
            print(f"{name}: ERROR empty", file=sys.stderr)
            return 2
        try:
            texts.append(raw.decode("utf-8"))
        except UnicodeDecodeError:
            print(f"{name}: ERROR not utf-8", file=sys.stderr)
            return 2
    codes = check(texts)
    label = ",".join(argv)
    if codes:
        for code in codes:
            print(f"{label}: {code}")
        return 1
    print(f"{label}: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
