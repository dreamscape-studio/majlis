#!/usr/bin/env python3
"""I-510: duplicate-assignment guard.

Read-only guard over assignment message text (files checked
together as one message). It rejects, exit 1, text that assigns
the same task number I-### to two different owners in the same
message, printing DUPLICATE_ASSIGNMENT with the task number and
the owners. Re-mentioning the task for the same owner passes.
Coordinated owner lists of any length (and/و/comma, either
order) count as owners, and I-0510 is the same task as I-510.
A named review label (Review:/مراجعة:) before an explicit
assignment does not drop that assignment; a review mention
with only an ambiguous لـ/for link is still not ownership. An explicitly negated mention
(Arabic or English historical negation) is not an assignment,
and a negation or review cue governs only its own mention,
not a later explicit assignment in the same clause. Reviewer,
acceptance and gate mentions are not ownership. Hidden text does
not count: fenced blocks (an unclosed fence hides to end of
file), blockquote lines, inline code and HTML comments are
stripped before checking. No assignment found at all fails
closed as NO_ASSIGNMENTS, exit 1. Unreadable, missing, empty or
non-UTF-8 input, or no arguments, exits 2 with no traceback.
"""
import re
import sys
from pathlib import Path

OWNER = r"(?:Muse\s*\d+|Leader|DreamScape)"
TASK = r"I-(\d+)"
AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")

FENCE_LINE = re.compile(r"^[ \t]*(```|~~~)")
HTML_COMMENT = re.compile(r"(?s)<!--.*?(?:-->|\Z)")
INLINE_CODE = re.compile(r"``[^`]*``|`[^`\n]*`")

# Strong negation anywhere in the clause negates the assignment
# (historical mention); weak negation counts only before it, so
# an unrelated بلا PASS / لا قرار later in the clause cannot hide
# a real assignment.
NEGATION_STRONG = re.compile(
    r"(?i)\b(?:not\s+assigned|no\s+longer|isn't|isnt|wasn't|wasnt)\b"
    r"|ليس|ليست|لم\s+يعد|لم\s+تعد|ما\s+عاد|غير\s+(?:مسند|مكلّف|مكلف)")
NEGATION_WEAK = re.compile(
    r"(?i)\b(?:not|no|never)\b"
    r"|(?:^|[\s\"'(«])(?:لا|لم|لن)(?=\s|$)")
REVIEW = re.compile(
    r"مراجع|مراجعة|راجع|إعادة\s+فحص|معيد\s+فحص"
    r"|(?i:\b(?:review|reviewer|recheck)\b)")
ACCEPTANCE = re.compile(
    r"قبول|بوابة|دمج|(?i:\b(?:acceptance|gate|merge)\b)")
CUE = re.compile(
    r"لك\s+يا|لك\b|لـ|إلى|ابدأ|ابدئي|نفّذ|نفذ|تنفيذ|مكلّف|مكلف"
    r"|تكليف|إسناد|أُسند|اسند|يُسند|يسند|مالك|صاحب|مسؤول"
    r"|(?i:\b(?:assigned|assign|owner|execute|executor|start|yours)\b)")

# Explicit task<->owner assignment patterns, either order.
PATTERNS = [
    # I-510 لك يا Muse 13 / I-510 لـ Muse 13 / assigned to / owner:
    re.compile(TASK + r"[^,،؛;\n]{0,30}?"
               r"(?:لك\s+يا|لـ|إلى|(?i:assigned\s+to|owner\s*:?|for|to))"
               r"\s*@?(" + OWNER + r")"),
    # تكليف Muse 13 بـ I-510 / assign Muse 13 to I-510
    re.compile(r"(?:تكليف|مكلّف|مكلف|(?i:assign))\s*@?(" + OWNER + r")"
               r"[^,،؛;\n]{0,20}?" + TASK),
    # إسناد I-510 إلى Muse 13 (covered above) / owner تنفيذ I-510
    re.compile(r"@?(" + OWNER + r")[^,،؛;\n]{0,30}?"
               r"(?:ابدأ|ابدئي|نفّذ|نفذ|تنفيذ|(?i:start|execute|execution))"
               r"[^,،؛;\n]{0,20}?" + TASK),
    # Muse 13: I-510  (assignment-list line)
    re.compile(r"^\s*[-*]?\s*@?(" + OWNER + r")\s*[:：]\s*" + TASK,
               re.M),
]
TASK_RE = re.compile(TASK)
OWNER_RE = re.compile(OWNER)
# Coordinated second owner right after an assignment match:
# "to Muse 13 and Muse 14", "لـ Muse 13 و Muse 14", "& Muse 14".
COORD_TAIL = re.compile(
    r"^\s*(?:and|و|&|\+)\s*(?:to|إلى|لـ)?\s*@?(" + OWNER + r")",
    re.I)
# A clause that is only a coordinated owner list of any length,
# as left by the comma split in "to Muse 13, Muse 14 and
# Muse 15" / ", and Muse 14": owners joined only by and/و/&/+
# and an optional to/إلى/لـ before each owner, nothing else.
BARE_OWNER_LIST = re.compile(
    r"^\s*(?:(?:and|و|&|\+)\s*)?(?:to|إلى|لـ)?\s*@?" + OWNER +
    r"(?:\s*(?:and|و|&|\+)\s*(?:to|إلى|لـ)?\s*@?" + OWNER + r")*\s*$",
    re.I)
# Strong explicit assignment cue inside a match. A named review
# label before such a match does not drop it; only an ambiguous
# لـ/for/to link under a review cue stays a reviewer mention.
EXPLICIT_CUE = re.compile(
    r"لك\s+يا|إسناد|أُسند|تكليف|مكلّف|مكلف"
    r"|(?i:\b(?:assigned\s+to|assign\b[^,،؛;\n]{0,40}?\bto|owner\s*:))")


def visible(text):
    kept, fence = [], None
    for line in text.splitlines():
        m = FENCE_LINE.match(line)
        if fence is None and m:
            fence = m.group(1)
            continue
        if fence is not None:
            if m and m.group(1) == fence:
                fence = None
            continue
        if line.lstrip().startswith(">"):
            continue
        kept.append(line)
    text = "\n".join(kept)
    text = HTML_COMMENT.sub("", text)
    return INLINE_CODE.sub("", text)


def norm_owner(raw):
    raw = re.sub(r"\s+", " ", raw.strip())
    m = re.match(r"(?i)Muse\s*(\d+)$", raw)
    return f"Muse {m.group(1)}" if m else raw


def clauses(text):
    # Split on sentence/clause boundaries and on بل / but, so a
    # negation or review cue governs only its own clause.
    parts = re.split(r"[\n؛;.!؟?،,]|\s+بل\s+|(?i:\s+but\s+)", text)
    return [p for p in parts if p.strip()]


def norm_task(raw):
    # I-0510 and I-510 are the same task.
    return str(int(raw))


def assignments(text):
    """Return {task_number: {owners}} from visible text."""
    found = {}
    last_tasks = []  # tasks of the previous clause's assignments
    pending_owners = []  # "Assign Muse 13, ..." awaiting its task
    for clause in clauses(visible(text.translate(AR_DIGITS))):
        if pending_owners and BARE_OWNER_LIST.match(clause):
            # Middle of a comma-split assign list before its task.
            pending_owners.extend(
                norm_owner(o) for o in OWNER_RE.findall(clause))
            continue
        assign_head = re.match(
            r"^\s*(?:تكليف|مكلّف|مكلف|(?i:assign))\s+@?" + OWNER +
            r"(?:\s*(?:and|و|&|\+)\s*@?" + OWNER + r")*\s*$",
            clause)
        if assign_head:
            pending_owners = [norm_owner(o)
                              for o in OWNER_RE.findall(clause)]
            continue
        if last_tasks and BARE_OWNER_LIST.match(clause):
            # ", Muse 14 and Muse 15" continuing the previous
            # assignment: every owner in the list counts.
            for task in last_tasks:
                for o in OWNER_RE.findall(clause):
                    found.setdefault(task, set()).add(norm_owner(o))
            continue
        matches = []
        for pat in PATTERNS:
            for m in pat.finditer(clause):
                groups = m.groups()
                if groups[0].isdigit():
                    task, owner = groups[0], groups[1]
                else:
                    owner, task = groups[0], groups[1]
                matches.append((m.start(), m.end(), norm_task(task),
                                norm_owner(owner), m))
        matches.sort(key=lambda x: (x[0], -(x[1] - x[0])))
        pairs = []
        prev_end = 0
        seen_spans = []
        for idx, (start, end, task, owner, m) in enumerate(matches):
            if any(start < e and s0 < end and (t, o) == (task, owner)
                   for s0, e, t, o in seen_spans):
                continue
            seen_spans.append((start, end, task, owner))
            # Negation/review cues govern only their own mention:
            # scope them to the text since the previous match and
            # after any earlier owner mention in that stretch, so
            # "not assigned to Muse 15 and I-510 assigned to ..."
            # or a leading "Review: Muse 16" cannot hide a later
            # explicit assignment in the same clause.
            prefix = clause[prev_end:start]
            cut = 0
            for om in OWNER_RE.finditer(prefix):
                cut = om.end()
            scoped = prefix[cut:] + m.group(0)
            prev_end = max(prev_end, end)
            # Trailing strong negation with no other owner/task
            # mention ("... لـ Muse 16 سابقًا ولم يعد كذلك")
            # also negates this mention.
            nxt = matches[idx + 1][0] if idx + 1 < len(matches) \
                else len(clause)
            trailing = clause[end:nxt]
            if NEGATION_STRONG.search(scoped) or (
                    NEGATION_STRONG.search(trailing)
                    and not OWNER_RE.search(trailing)
                    and not TASK_RE.search(trailing)):
                continue
            if NEGATION_WEAK.search(scoped):
                continue
            if ACCEPTANCE.search(m.group(0)):
                continue
            if REVIEW.search(scoped) and not EXPLICIT_CUE.search(
                    m.group(0)):
                continue
            owners = [owner]
            # A second owner inside the match span, e.g.
            # "Assign Muse 13 and Muse 14 to I-510".
            for om in OWNER_RE.finditer(m.group(0)):
                o = norm_owner(om.group(0))
                if o not in owners and not REVIEW.search(
                        m.group(0)[max(0, om.start() - 20):om.start()]):
                    owners.append(o)
            # Coordinated owners right after the match.
            tail = clause[end:]
            while True:
                cm = COORD_TAIL.match(tail)
                if not cm:
                    break
                o = norm_owner(cm.group(1))
                if o not in owners:
                    owners.append(o)
                tail = tail[cm.end():]
            pairs.extend((task, o) for o in owners)
        if not pairs and not matches:
            list_to_task = re.match(
                r"^\s*(?:(?:and|و|&|\+)\s*)?@?" + OWNER +
                r"(?:\s*(?:and|و|&|\+)\s*@?" + OWNER + r")*"
                r"\s+(?:to|إلى)\s+" + TASK + r"\s*$", clause, re.I)
            if list_to_task and not NEGATION_STRONG.search(clause) \
                    and not NEGATION_WEAK.search(clause) \
                    and not REVIEW.search(clause):
                pairs = [(norm_task(list_to_task.group(1)), o)
                         for o in pending_owners +
                         [norm_owner(o)
                          for o in OWNER_RE.findall(clause)]]
            tasks = [norm_task(t) for t in TASK_RE.findall(clause)]
            owners = [norm_owner(o) for o in OWNER_RE.findall(clause)]
            if not pairs and len(set(tasks)) == 1 and owners and CUE.search(clause) \
                    and not NEGATION_STRONG.search(clause) \
                    and not NEGATION_WEAK.search(clause) \
                    and not REVIEW.search(clause) \
                    and not ACCEPTANCE.search(clause):
                pairs = [(tasks[0], o) for o in owners]
        pending_owners = []
        for task, owner in pairs:
            found.setdefault(task, set()).add(owner)
        last_tasks = sorted({t for t, _ in pairs})
    return found

def check(texts):
    found = assignments("\n".join(texts))
    if not found:
        return ["NO_ASSIGNMENTS"]
    codes = []
    for task in sorted(found, key=int):
        owners = sorted(found[task])
        if len(owners) > 1:
            codes.append(
                f"DUPLICATE_ASSIGNMENT I-{task}: {', '.join(owners)}")
    return codes


def main(argv):
    if not argv:
        print("ERROR: no input files", file=sys.stderr)
        return 2
    texts = []
    for name in argv:
        try:
            raw = Path(name).read_bytes()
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
