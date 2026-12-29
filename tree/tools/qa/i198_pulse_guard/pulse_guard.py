#!/usr/bin/env python3
"""I-198 scheduled-check pulse guard (stdlib only, no network).

Checks a pulse text for five required fields and fails closed:

- pulse type (labelled ``Pulse type:`` / ``نوع النبضة:`` or an explicit
  phrase such as ``scheduled check`` / ``فحص مجدول``);
- unread count (labelled ``unread`` / ``غير المقروء`` with a
  non-negative integer; Arabic-Indic digits accepted);
- a numbered task id ``I-<number>`` or an explicit statement that
  there is no active numbered task;
- a next step (labelled) or a blocker together with who can unblock it;
- a non-empty ``NOT TESTED`` section/label.

Unread counts may legitimately change while a check runs, so two
distinct values are accepted only when one is explicitly labelled as
the count at check time (``at check`` / ``عند الفحص`` / ``before
reading`` / ``قبل القراءة``) and the other as the count after reading
(``after reading`` / ``بعد القراءة``). Unlabelled conflicting values
fail. An unlabelled repeat of one of those two phased values adds no
new value and is tolerated.

Exit codes: 0 = pass, 1 = check failed (issue codes printed),
2 = invalid input (unreadable / non-UTF-8 / oversized / deeply nested /
bad arguments). Output contains only fixed safe tokens; untrusted
values from the checked text are never echoed. No tracebacks.
"""
import argparse
import json
import re
import sys

MAX_BYTES_DEFAULT = 2_000_000
MAX_DEPTH = 200
MAX_LINE = 100_000

# Arabic-Indic and Eastern Arabic digits -> ASCII, for number parsing.
_DIGITS = {ord(c): str(i) for i, c in enumerate("٠١٢٣٤٥٦٧٨٩")}
_DIGITS.update({ord(c): str(i) for i, c in enumerate("۰۱۲۳۴۵۶۷۸۹")})


class InvalidInput(Exception):
    def __init__(self, code):
        self.code = code


def _norm_digits(text):
    return text.translate(_DIGITS)


def _check_shape(text):
    if "\x00" in text:
        raise InvalidInput("NUL_BYTE")
    depth = 0
    pairs = {"{": "}", "[": "]", "(": ")"}
    closers = set(pairs.values())
    for line in text.splitlines():
        if len(line) > MAX_LINE:
            raise InvalidInput("LINE_TOO_LONG")
    for ch in text:
        if ch in pairs:
            depth += 1
            if depth > MAX_DEPTH:
                raise InvalidInput("DEEP_NESTING")
        elif ch in closers:
            depth = max(0, depth - 1)


# ---------------------------------------------------------------- pulse type

# Canonical pulse types and the keywords that name them, in label values
# and in explicit phrases. Order matters only for readability; a value
# matching two different canonical types is a conflict.
_TYPE_KEYWORDS = [
    ("scheduled", re.compile(
        r"scheduled|مجدول|مجدولة", re.IGNORECASE)),
    ("follow_up", re.compile(
        r"follow[\s\-_]*up|متابعة", re.IGNORECASE)),
    ("delivery", re.compile(
        r"delivery|delivering|تسليم", re.IGNORECASE)),
    ("idle", re.compile(
        r"\bidle\b|خامل|انتظار", re.IGNORECASE)),
]

_PULSE_TYPE_LABEL = re.compile(
    r"(?:pulse[ \t]*type|type[ \t]*of[ \t]*pulse|نوع[ \t]+النبضة|نوع[ \t]+النبض)[ \t]*[:：=][ \t]*([^\n;؛|]*)",
    re.IGNORECASE,
)

# Explicit phrases that state a pulse type without a label. Deliberately
# narrow (a bare noun like "delivery" in a next-step sentence is not a
# pulse-type claim).
_TYPE_PHRASES = [
    ("scheduled", re.compile(
        r"scheduled[\s\-_]*check|فحص\s+مجدول|نبضة\s+فحص\s+مجدول|"
        r"scheduled[\s\-_]*pulse|نبضة\s+مجدولة", re.IGNORECASE)),
    ("follow_up", re.compile(
        r"follow[\s\-_]*up[\s\-_]*(?:check|pulse)|فحص\s+متابعة|نبضة\s+متابعة",
        re.IGNORECASE)),
    ("delivery", re.compile(
        r"delivery\s+pulse|نبضة\s+تسليم", re.IGNORECASE)),
    ("idle", re.compile(
        r"idle\s+pulse|نبضة\s+انتظار|نبضة\s+خاملة", re.IGNORECASE)),
]


def _pulse_types(text):
    """Return the set of distinct pulse types the text claims."""
    types = set()
    for m in _PULSE_TYPE_LABEL.finditer(text):
        value = m.group(1).strip(" \t.*-–—")
        if not value:
            continue
        matched = {name for name, pat in _TYPE_KEYWORDS if pat.search(value)}
        if matched:
            types |= matched
        else:
            # An unrecognised labelled value still claims a type; keep a
            # normalized token so two different claims conflict, while a
            # repeat of the same claim does not.
            token = re.sub(r"\s+", " ", value.lower())
            token = token.split("(")[0].strip(" .,،")
            if token:
                types.add("label:" + token)
    for name, pat in _TYPE_PHRASES:
        if pat.search(text):
            types.add(name)
    return types


# ---------------------------------------------------------------- unread

_UNREAD_LABEL = re.compile(
    r"(?:unread(?:\s+count)?|غير\s+المقروء(?:ة)?|غير\s+مقروء(?:ة)?|"
    r"عدد\s+غير\s+المقروء(?:ة)?)",
    re.IGNORECASE,
)
_AT_CHECK = re.compile(
    r"at\s+(?:the\s+)?(?:check|start)|before\s+reading|initially|"
    r"عند\s+الفحص|قبل\s+القراءة|في\s+البداية|عند\s+البدء",
    re.IGNORECASE,
)
_AFTER_READING = re.compile(
    r"after\s+(?:reading|processing|the\s+check)|"
    r"بعد\s+القراءة|بعد\s+المعالجة|بعد\s+الفحص",
    re.IGNORECASE,
)
# First value-like token: signed/decimal number, or a bare word.
_VALUE_TOKEN = re.compile(r"([+\-]?\d[\d,_]*(?:\.\d+)?|[^\s:：=,،;؛|()\[\]]+)")


def _unread_entries(text):
    """Return (entries, saw_label, saw_invalid).

    entries is a list of (value:int, phase) where phase is "at",
    "after", or None. Parsing is per clause (split on newline, ``;``,
    ``؛``, ``|``) so a phase phrase binds to the count in its clause.
    """
    entries, saw_label, saw_invalid = [], False, False
    for clause in re.split(r"[\n;؛|]", text):
        for m in _UNREAD_LABEL.finditer(clause):
            saw_label = True
            phase = None
            if _AT_CHECK.search(clause):
                phase = "at"
            if _AFTER_READING.search(clause):
                phase = "after" if phase is None else "both"
            tail = _norm_digits(clause[m.end():])
            # Drop phase phrases and filler between label and value.
            tail = _AT_CHECK.sub(" ", tail)
            tail = _AFTER_READING.sub(" ", tail)
            tail = re.sub(
                r"^\s*(?:count|عدد|messages?|رسائل|is|was|هو|هي|كان)?\s*[:：=]?\s*",
                "", tail, flags=re.IGNORECASE)
            vm = _VALUE_TOKEN.search(tail)
            if vm is None:
                # Maybe the number precedes the label: "8 unread".
                head = _norm_digits(clause[:m.start()])
                hm = re.search(r"([+\-]?\d[\d,_]*(?:\.\d+)?)\s*$", head)
                if hm is None:
                    saw_invalid = True
                    continue
                token = hm.group(1)
            else:
                token = vm.group(1).strip(".,،")
            if re.fullmatch(r"\d[\d,_]*", token):
                entries.append((int(token.replace(",", "").replace("_", "")),
                                phase))
            else:
                # Negative, decimal, or non-numeric value.
                saw_invalid = True
    return entries, saw_label, saw_invalid


def _unread_issues(text):
    entries, saw_label, saw_invalid = _unread_entries(text)
    if not saw_label:
        return ["MISSING_UNREAD"]
    issues = []
    if saw_invalid:
        issues.append("UNREAD_INVALID")
    values = {v for v, _ in entries}
    if len(values) > 1:
        phased = {}
        for value, phase in entries:
            if phase in ("at", "after"):
                phased.setdefault(phase, set()).add(value)
        explained = (
            len(values) == 2
            and len(phased.get("at", set())) == 1
            and len(phased.get("after", set())) == 1
            and phased["at"] != phased["after"]
        )
        if not explained:
            issues.append("CONFLICTING_UNREAD")
    if not entries and not saw_invalid:
        issues.append("UNREAD_INVALID")
    return issues


# ---------------------------------------------------------------- task

_TASK_ID = re.compile(r"\bI-\d+\b")
_NO_TASK = re.compile(
    r"no\s+(?:active|numbered)(?:\s+(?:active|numbered))?\s+task|"
    r"no\s+task\s+(?:assigned|active|currently)|"
    r"لا\s+(?:توجد\s+)?مهمة\s+مرقمة(?:\s+نشطة)?|"
    r"لا\s+مهمة\s+نشطة|بدون\s+مهمة\s+مرقمة(?:\s+نشطة)?|"
    r"ليست\s+هناك\s+مهمة\s+مرقمة",
    re.IGNORECASE,
)
# Explicit "this is my current/active task" claims. Mentioning another
# task for review, assignment, or a next step is normal and is NOT a
# contradiction, so these patterns stay narrow and clause-local.
_ACTIVE_TASK = re.compile(
    r"(?:current|active|numbered)\s+task\s*[:：=]?\s*I-\d+|"
    r"task\s*[:：=]\s*I-\d+|"
    r"working\s+on\s+(?:task\s+)?I-\d+|"
    r"المهمة\s+(?:الحالية|النشطة|المرقمة)\s*[:：=]?\s*I-\d+|"
    r"المهمة\s*[:：=]\s*I-\d+|"
    r"أعمل\s+على\s+(?:المهمة\s+)?I-\d+|"
    r"مهمتي\s+(?:الحالية\s+)?I-\d+",
    re.IGNORECASE,
)


def _task_issues(text):
    has_id = bool(_TASK_ID.search(text))
    no_task = bool(_NO_TASK.search(text))
    if not has_id and not no_task:
        return ["MISSING_TASK"]
    if no_task and _ACTIVE_TASK.search(text):
        return ["CONFLICTING_TASK"]
    return []


# ---------------------------------------------------------------- next step

_NEXT_STEP_LABEL = re.compile(
    r"(?:next[ \t]+(?:step|action)|الخطوة[ \t]+التالية|الخطوة[ \t]+القادمة)"
    r"[ \t]*(?:is|هي)?[ \t]*[:：=]?[ \t]*([^\n;؛|]*)|"
    r"(?:next|التالي)[ \t]*[:：=][ \t]*([^\n;؛|]*)",
    re.IGNORECASE,
)
_BLOCKER = re.compile(r"\bblocker\b|المانع|العائق|عائق|مانع", re.IGNORECASE)
_UNBLOCK_OWNER = re.compile(
    r"who\s+can\s+unblock|unblocked\s+by|unblock\s+owner|"
    r"من\s+يفك(?:ه|ها)?|يفكه|بانتظار|عند\s+\S+\s+يفك",
    re.IGNORECASE,
)


def _next_step_issues(text):
    lines = text.splitlines()
    for idx, line in enumerate(lines):
        m = _NEXT_STEP_LABEL.search(line)
        if m:
            content = m.group(1) if m.group(1) is not None else m.group(2)
            if content and content.strip(" \t.*-–—"):
                return []
            # Label alone on its line: content may follow on the next
            # non-empty line.
            for nxt in lines[idx + 1:]:
                if nxt.strip():
                    # Another labelled field is not next-step content.
                    if (_NOT_TESTED_LABEL.search(nxt)
                            or _UNREAD_LABEL.search(nxt)
                            or _PULSE_TYPE_LABEL.search(nxt)
                            or _NEXT_STEP_LABEL.search(nxt)):
                        break
                    return []
    if _BLOCKER.search(text) and _UNBLOCK_OWNER.search(text):
        return []
    return ["MISSING_NEXT_STEP"]


# ---------------------------------------------------------------- NOT TESTED

_NOT_TESTED_LABEL = re.compile(
    r"(?:NOT\s+TESTED|لم\s+يتم\s+اختبار(?:ه|ها)?|لم\s+يُختبر|"
    r"غير\s+مُختبَر|غير\s+مختبر)",
    re.IGNORECASE,
)
_SIGNATURE = re.compile(
    r"^\s*(?:Muse\s+\d+(?:\s*[,،]?\s*G\d+/\d+)?|G\d+/\d+|[-–—*•\s]*)$",
    re.IGNORECASE)


def _not_tested_issues(text):
    lines = text.splitlines()
    for idx, line in enumerate(lines):
        m = _NOT_TESTED_LABEL.search(line)
        if not m:
            continue
        rest = line[m.end():].strip(" \t:：=.*-–—")
        if rest:
            return []
        for nxt in lines[idx + 1:]:
            if _SIGNATURE.match(nxt):
                continue
            if nxt.strip():
                return []
    return ["MISSING_NOT_TESTED"]


# ---------------------------------------------------------------- check

def check_text(text):
    """Return a sorted list of issue codes; empty list means pass."""
    if not isinstance(text, str):
        raise InvalidInput("NOT_TEXT")
    _check_shape(text)
    issues = []

    types = _pulse_types(text)
    if not types:
        issues.append("MISSING_PULSE_TYPE")
    elif len(types) > 1:
        issues.append("CONFLICTING_PULSE_TYPE")

    issues += _unread_issues(text)
    issues += _task_issues(text)
    issues += _next_step_issues(text)
    issues += _not_tested_issues(text)
    return sorted(set(issues))


class _Parser(argparse.ArgumentParser):
    def error(self, message):  # never echo untrusted argument values
        print("INVALID_INPUT:BAD_ARGUMENTS")
        raise SystemExit(2)


def main(argv=None):
    parser = _Parser(prog="pulse_guard.py")
    parser.add_argument("path", nargs="?", default="-",
                        help="pulse text file to check, or - / omitted "
                             "for stdin")
    parser.add_argument("--max-bytes", type=int, default=MAX_BYTES_DEFAULT)
    parser.add_argument("--json", action="store_true")
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code or 0)
    try:
        if args.max_bytes <= 0:
            raise InvalidInput("BAD_ARGUMENTS")
        if args.path == "-":
            raw = sys.stdin.buffer.read(args.max_bytes + 1)
        else:
            with open(args.path, "rb") as fh:
                raw = fh.read(args.max_bytes + 1)
        if len(raw) > args.max_bytes:
            raise InvalidInput("INPUT_TOO_LARGE")
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            raise InvalidInput("NOT_UTF8")
        issues = check_text(text)
    except InvalidInput as exc:
        if args.json:
            print(json.dumps({"result": "invalid", "issues": [exc.code]}))
        else:
            print("INVALID_INPUT:" + exc.code)
        return 2
    except (OSError, ValueError):
        if args.json:
            print(json.dumps({"result": "invalid", "issues": ["UNREADABLE"]}))
        else:
            print("INVALID_INPUT:UNREADABLE")
        return 2
    if issues:
        if args.json:
            print(json.dumps({"result": "fail", "issues": issues}))
        else:
            print("FAIL " + " ".join(issues))
        return 1
    if args.json:
        print(json.dumps({"result": "pass", "issues": []}))
    else:
        print("PASS")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        sys.exit(2)
    except Exception:  # fail closed, no traceback, no untrusted echo
        print("INVALID_INPUT:INTERNAL")
        sys.exit(2)
