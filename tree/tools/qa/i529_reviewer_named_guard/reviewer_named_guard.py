#!/usr/bin/env python3
"""I-529 reviewer-named guard for numbered delivery reports.

Every numbered delivery must explicitly name a non-executor reviewer,
and the executor must not review (or close) their own work.

Fail-closed findings (exit 1, JSON, line numbers, never echoing the
report text):

* ``REVIEWER_NOT_NAMED`` -- no visible line names a reviewer.
  ``المراجعة لغير المنفذ`` / ``المراجع يسميه Leader`` / ``reviewer:
  TBD`` do not name anyone, and neither does a bare ``@Muse 15``
  mention, nor a name hidden in fenced code (closed or not),
  indented code, a quote line, inline code, or an HTML comment.
* ``EXECUTOR_NOT_NAMED`` -- no visible line names the executor, so
  reviewer != executor cannot be verified.
* ``REVIEWER_IS_EXECUTOR`` -- a named reviewer is the executor,
  under any spelling (``Muse 11`` / ``Muse11`` / ``G1/11``).  One
  self-reviewer beside a real reviewer still fails.
* ``SELF_REVIEW_CLAIM`` -- the report claims self-review or
  self-closure (``راجعت عملي``, ``إغلاق ذاتي``, ``self-review``,
  ``reviewed my own``) without a negation (``بلا إغلاق ذاتي`` and
  ``لا أراجع عملي`` pass).

A reviewer is named by an explicit field (``المراجع غير المنفذ:
Muse 15``, ``reviewer: Muse 15``) or an explicit review phrase
(``لمراجعة Muse 15 كغير منفذ``, ``إعادة مراجعة Muse 15``,
``يراجعها Muse 15``, ``review by Muse 15``).  The executor is
named by ``المنفذ:`` / ``executor:``, a delivery title
(``تسليم Muse 11``), or ``by Muse 11``.  Identities are ``Muse N``
(also ``GN/N``), ``Leader``, or a plain name token in an explicit
field that is not a placeholder.

Unreadable input, a directory, invalid UTF-8, or a wrong argument
count exits 2 with ``INPUT_UNREADABLE`` and no traceback.
Read-only, standard library only.
"""

import json
import re
import sys

CODE_REVIEWER_NOT_NAMED = "REVIEWER_NOT_NAMED"
CODE_EXECUTOR_NOT_NAMED = "EXECUTOR_NOT_NAMED"
CODE_REVIEWER_IS_EXECUTOR = "REVIEWER_IS_EXECUTOR"
CODE_SELF_REVIEW = "SELF_REVIEW_CLAIM"
CODE_INPUT_UNREADABLE = "INPUT_UNREADABLE"

_FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
_QUOTE_RE = re.compile(r"^\s{0,3}>")
_INDENTED_CODE_RE = re.compile(r"^(?: {4}|\t)(?![-*•]\s|\d+[.)]\s)")
_INLINE_CODE_RE = re.compile(r"(`+)(?:(?!\1).)*\1")
_HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)

# An identity: Muse N (any spacing), G<group>/N badge, or Leader.
_IDENTITY_RE = re.compile(
    r"(?<![A-Za-z0-9])Muse\s*(\d{1,3})\b|(?<![A-Za-z0-9])G\d{1,2}\s*/\s*(\d{1,3})\b|(?<![A-Za-z0-9])(Leader)\b",
    re.IGNORECASE)

_PLACEHOLDER_RE = re.compile(
    r"^(?:tbd|todo|n/a|na|unknown|none|null|pending|to\s+be\b|"
    r"غير\s+مسمى|غير\s+معروف|قيد\s+التحديد|سيتم|سوف|يحدد|يُحدد|"
    r"سيحدد|يسميه|يسمّيه|لاحقًا|لاحقا|فيما\s+بعد|غير\s+المنفذ|"
    r"non-?executor|\.{2,}|…|[-—–])\b", re.IGNORECASE)

_REVIEWER_FIELD_RE = re.compile(
    r"(?:المراجع(?:ة)?(?:\s+غير\s+المنفذ)?|مراجع\s+غير\s+المنفذ|"
    r"reviewer(?:\s*\(non-?executor\))?)\s*(?:هو|هي)?\s*[:：]\s*(.+)$",
    re.IGNORECASE)
_REVIEWER_PHRASE_RE = re.compile(
    r"(?:لمراجعة|إعادة\s+مراجعة|المراجعة\s+لغير\s+المنفذ|مراجعة|يراجعها|يراجعه|تراجعها|"
    r"re-?review\s+by|review\s+by|reviewed\s+by)\s+"
    r"(?:غير\s+المنفذ\s+)?"
    r"(Muse\s*\d{1,3}|G\d{1,2}\s*/\s*\d{1,3}|Leader)\b",
    re.IGNORECASE)
_EXECUTOR_FIELD_RE = re.compile(
    r"(?:(?<!غير )المنفذ(?:ة)?|(?<!non-)(?<!non )executor|implemented\s+by|delivered\s+by)\s*"
    r"(?:هو|هي)?\s*[:：]\s*(.+)$", re.IGNORECASE)
_EXECUTOR_TITLE_RE = re.compile(
    r"(?:تسليم|تقرير)\s+(?:(?!\S*مراجع)\S+\s+){0,3}?"
    r"(Muse\s*\d{1,3}|G\d{1,2}\s*/\s*\d{1,3})\b", re.IGNORECASE)
_EXECUTOR_BY_RE = re.compile(
    r"\bby\s+(Muse\s*\d{1,3}|G\d{1,2}\s*/\s*\d{1,3})\b",
    re.IGNORECASE)

_SELF_REVIEW_RE = re.compile(
    r"راجعت\s+(?:عملي|تسليمي|نفسي|المهمة\s+بنفسي)|"
    r"أراجع\s+عملي|مراجعة\s+ذاتية|إغلاق\s+ذاتي|أغلقت\s+(?:المهمة|تسليمي)"
    r"(?:\s+بنفسي)?|self[-\s]?review(?:ed)?|reviewed\s+my\s+own|"
    r"closed\s+my\s+own", re.IGNORECASE)
_NEGATION_RE = re.compile(
    r"(?:بلا|بدون|لا|لن|ما|ليس|ليست|لم|غير|no|not|never|without)\s*$",
    re.IGNORECASE)


def _visible_lines(text):
    """Yield (lineno, line) with hidden text removed.

    Fenced code (an unclosed fence hides to end of file), indented
    code, quote lines, HTML comments (an unclosed one hides the
    rest), and inline code spans never name anyone.
    """
    text = _HTML_COMMENT_RE.sub(
        lambda m: "\n" * m.group(0).count("\n"), text)
    if "<!--" in text:
        text = text[:text.index("<!--")]
    fence = None
    for lineno, raw in enumerate(text.splitlines(), 1):
        fence_match = _FENCE_RE.match(raw)
        if fence is not None:
            if fence_match and fence_match.group(1)[0] == fence:
                fence = None
            continue
        if fence_match:
            fence = fence_match.group(1)[0]
            continue
        if _QUOTE_RE.match(raw):
            continue
        if _INDENTED_CODE_RE.match(raw):
            continue
        yield lineno, _INLINE_CODE_RE.sub("", raw)


def _identity(token):
    """Normalize an identity token: 'muse11', 'leader', or a name."""
    match = _IDENTITY_RE.search(token)
    if match:
        number = match.group(1) or match.group(2)
        if number:
            return "muse" + str(int(number))
        return "leader"
    cleaned = token.strip(" \t*_.…-—–:：،,؛;()[]")
    cleaned = re.split(r"[\s،,؛;()\[\]]", cleaned)[0]
    if not cleaned or _PLACEHOLDER_RE.match(cleaned):
        return None
    if not re.search(r"[^\W_]", cleaned, re.UNICODE):
        return None
    return cleaned.lower()


def _field_identity(rest):
    """Identity named at the start of an explicit field's value."""
    rest = rest.strip(" \t*_")
    if not rest or _PLACEHOLDER_RE.match(rest):
        return None
    return _identity(rest)


def _field_identities(rest):
    """Every identity named in an explicit field's value (I-529 R1).

    "المراجع غير المنفذ: Muse 15 وMuse 11" names two reviewers; the
    executor among them must still fail, so a field is never read as
    only its first identity.  A placeholder value names nobody.
    """
    rest = rest.strip(" \t*_")
    if not rest or _PLACEHOLDER_RE.match(rest):
        return []
    identities = []
    for match in _IDENTITY_RE.finditer(rest):
        identity = _identity(match.group(0))
        if identity and identity not in identities:
            identities.append(identity)
    if identities:
        return identities
    identity = _field_identity(rest)
    return [identity] if identity else []


def check(text):
    """Return a list of findings for one delivery report text."""
    executors = set()
    reviewers = []  # (lineno, identity)
    findings = []
    for lineno, line in _visible_lines(text):
        field = _REVIEWER_FIELD_RE.search(line)
        if field:
            for identity in _field_identities(field.group(1)):
                reviewers.append((lineno, identity))
        else:
            for phrase in _REVIEWER_PHRASE_RE.finditer(line):
                identity = _identity(phrase.group(1))
                if identity:
                    reviewers.append((lineno, identity))
                # A conjoined second reviewer ("لمراجعة Muse 15
                # وMuse 11") is named too; the executor among them
                # must still fail (I-529 R1).
                tail = line[phrase.end():]
                for extra in re.finditer(
                        r"(?:^|\s)(?:و\s*|and\s+|،\s*|,\s*)"
                        r"(Muse\s*\d{1,3}|G\d{1,2}\s*/\s*\d{1,3}"
                        r"|Leader)\b", tail, re.IGNORECASE):
                    extra_id = _identity(extra.group(1))
                    if extra_id:
                        reviewers.append((lineno, extra_id))
        field = _EXECUTOR_FIELD_RE.search(line)
        if field:
            executors.update(_field_identities(field.group(1)))
        for pattern in (_EXECUTOR_TITLE_RE, _EXECUTOR_BY_RE):
            for match in pattern.finditer(line):
                identity = _identity(match.group(1))
                if identity:
                    executors.add(identity)
        for match in _SELF_REVIEW_RE.finditer(line):
            before = line[max(0, match.start() - 24):match.start()]
            if not _NEGATION_RE.search(before):
                findings.append({"code": CODE_SELF_REVIEW,
                                 "line": lineno})
    if not reviewers:
        findings.append({"code": CODE_REVIEWER_NOT_NAMED,
                         "line": None})
    if not executors:
        findings.append({"code": CODE_EXECUTOR_NOT_NAMED,
                         "line": None})
    for lineno, identity in reviewers:
        if identity in executors:
            findings.append({"code": CODE_REVIEWER_IS_EXECUTOR,
                             "line": lineno})
    return findings


def main(argv):
    if len(argv) != 2:
        print(json.dumps({"code": CODE_INPUT_UNREADABLE,
                          "error": "usage: "
                                   "reviewer_named_guard.py FILE"}))
        return 2
    try:
        with open(argv[1], "r", encoding="utf-8") as handle:
            text = handle.read()
    except (OSError, UnicodeDecodeError) as exc:
        print(json.dumps({"code": CODE_INPUT_UNREADABLE,
                          "error": type(exc).__name__}))
        return 2
    findings = check(text)
    if findings:
        print(json.dumps({"ok": False, "findings": findings},
                         ensure_ascii=False))
        return 1
    print(json.dumps({"ok": True, "findings": []}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
