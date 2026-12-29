#!/usr/bin/env python3
"""I-501 seq-claim guard for pulses/deliveries (stdlib, read-only).

Fails closed on a read-up-to claim that is not traceable to one
explicit seq number bound to that claim itself:

- a read claim (Arabic or English, Arabic-Indic digits understood)
  with no explicit seq number bound to it: SEQ_CLAIM_WITHOUT_NUMBER
  (a number bound to another claim in the same phrase, a number in
  the next phrase, an unread count, a date, or a bare ``seq`` word
  does not cover it; R1 tracks each claim separately);
- two different numbers bound to read claims in one text:
  SEQ_CLAIM_CONTRADICTORY;
- a malformed seq token in a read claim (``seq abc``, ``seq -5``,
  ``seq 0``, thousands separators or a decimal): SEQ_CLAIM_INVALID;
- no read claim at all: NO_SEQ_CLAIM.

Plain seq references (a reply/delivery/assignment seq) are not read
claims. A negated read statement is not a claim. Output is JSON
codes only; input is never echoed. Exit: 0 clean, 1 violations,
2 unreadable input (dominates, no traceback).
"""
import json
import re
import sys
from pathlib import Path

_DIGITS = {}
for _i in range(10):
    _DIGITS[chr(0x660 + _i)] = str(_i)   # Arabic-Indic
    _DIGITS[chr(0x6F0 + _i)] = str(_i)   # Eastern Arabic-Indic
_TRANSLATE = str.maketrans(_DIGITS)

# A read verb/noun form that can carry an up-to claim.
_READ = re.compile(
    r"قرأت|قرأنا|اطّلعت|اطلعت|آخر\s+seq\s+مقروء|آخر\s+مقروء"
    r"|(?<![\w-])read(?![\w-])|last\s+read\s+seq|(?<![A-Za-z0-9_])lastReadSeq|(?<![A-Za-z0-9_])last_read_seq",
    re.I)
# The up-to marker, or a seq token, makes it a seq-read claim.
_UPTO_WORD = re.compile(
    r"حتى|إلى|الى|آخر\s+مقروء"
    r"|(?<![\w-])(?:through|up\s+to|until|to)(?![\w-])", re.I)
_UPTO = re.compile(
    _UPTO_WORD.pattern
    + r"|(?<![A-Za-z0-9_])seq(?![a-zA-Z])" + r"|(?<![A-Za-z0-9_])lastReadSeq|(?<![A-Za-z0-9_])last_read_seq", re.I)
# A seq right after one of these is a plain reference, not the claim.
_REFERENCE = re.compile(
    r"ردًا\s+على|ردا\s+على|تسليم|تكليف|إسناد|اسناد|حكم|ملخص"
    r"|reply\s+to|delivery|assignment", re.I)
_NEG_BEFORE = re.compile(
    r"(?:لم|لن|ما|لا|did\s+not|haven't|hasn't|not|never)\s+\Z", re.I)

# seq token plus whatever follows it in the phrase.
_SEQ_TOKEN = re.compile(
    r"(?<![A-Za-z0-9_])(?:seq|lastReadSeq|last_read_seq)"
    r"(?:\s+مقروء)?\s*[:=#]?\s*"
    r"([^\s،;؛!؟?()\[\]{}<>\"'«»]+)?", re.I)
# Bare number bound right after an up-to marker (no seq label).
_BARE = re.compile(
    r"(?:حتى|إلى|الى|آخر\s+مقروء|through|up\s+to|until)\s*[:=]?\s*(\d+)"
    r"(?!\d|%|٪|[:./-]\d)"
    r"(?!\s*(?:رسائل|رسالة|ملفات|ملف|مهام|بايت|messages?|files?|tasks?|bytes?)\b)",
    re.I)
_VALID_NUM = re.compile(r"\d+\Z")


def _phrases(text):
    """Phrase spans: sentence punctuation, blank lines, list items.

    A single wrapped newline stays inside its phrase; a newline that
    starts a bullet/heading starts a new phrase.
    """
    spans = []
    start = 0
    for match in re.finditer(
            r"[.؛;!?؟](?=\s|$)|(?:\n\s*){2,}|\n(?=\s*(?:[-*•#]|\d+[.)]\s))",
            text):
        spans.append((start, match.end()))
        start = match.end()
    spans.append((start, len(text)))
    return [(lo, hi) for lo, hi in spans if text[lo:hi].strip()]


def check_text(text):
    text = text.translate(_TRANSLATE)
    codes = set()
    numbers = set()
    claims = 0
    for lo, hi in _phrases(text):
        phrase = text[lo:hi]
        # R1: track each read claim separately inside the phrase.
        # A claim segment runs from its read form to the next read
        # form (the phrase preamble rides with the first segment, so
        # an up-to word before the read form still counts). A number
        # bound to a neighbouring claim never covers this one.
        anchors = [
            (m.start(),
             bool(_NEG_BEFORE.search(
                 phrase[max(0, m.start() - 16):m.start()])))
            for m in _READ.finditer(phrase)]
        if not anchors:
            continue
        segments = []
        for index, (start, negated) in enumerate(anchors):
            seg_lo = 0 if index == 0 else start
            seg_hi = (anchors[index + 1][0]
                      if index + 1 < len(anchors) else len(phrase))
            segments.append((phrase[seg_lo:seg_hi], start - seg_lo,
                             negated))
        for segment, read_start, negated in segments:
            # A claim needs a non-negated read form plus an up-to
            # marker or a seq token in its own segment.
            if negated or not _UPTO.search(segment):
                continue
            claims += 1
            # Only seq tokens from the claim itself count: at/after
            # the read form or its up-to word, and not a plain
            # reference.
            upto = _UPTO_WORD.search(segment)
            threshold = min(
                [read_start] + ([upto.start()] if upto else []))
            bound = []
            invalid = False
            for match in _SEQ_TOKEN.finditer(segment):
                if match.start() < threshold:
                    continue
                before = segment[max(0, match.start() - 40):
                                 match.start()]
                ref = _REFERENCE.search(before)
                if ref and not _READ.search(before[ref.end():]):
                    continue
                token = match.group(1)
                if token is None:
                    continue
                token = token.strip("*_`.,:")
                if _VALID_NUM.match(token):
                    if int(token) == 0:
                        invalid = True
                    else:
                        bound.append(int(token))
                elif token.lower() in ("and", "or", "then", "the",
                                       "unread"):
                    # A conjunction after a bare seq (``seq and
                    # read ...``) is a missing number, not malformed.
                    pass
                elif (re.search(r"[0-9A-Za-z]", token)
                        or token.startswith("-")):
                    # seq abc / seq -5 / seq 22,999 / seq 22793.5
                    invalid = True
                # An Arabic word after a bare seq is a missing number.
            if not bound and not invalid:
                bare = _BARE.search(segment)
                if bare and int(bare.group(1)) != 0:
                    bound.append(int(bare.group(1)))
            if invalid:
                codes.add("SEQ_CLAIM_INVALID")
            elif not bound:
                codes.add("SEQ_CLAIM_WITHOUT_NUMBER")
            numbers.update(bound)
    if claims == 0:
        codes.add("NO_SEQ_CLAIM")
    if len(numbers) > 1:
        codes.add("SEQ_CLAIM_CONTRADICTORY")
    return sorted(codes)


def check_file(path):
    try:
        text = Path(path).read_bytes().decode("utf-8")
        if not text.strip():
            return 2, ["UNREADABLE_INPUT"]
    except (OSError, UnicodeDecodeError):
        return 2, ["UNREADABLE_INPUT"]
    codes = check_text(text)
    return (1 if codes else 0), codes


def main(argv):
    if len(argv) < 2:
        print(json.dumps({"codes": ["UNREADABLE_INPUT"], "ok": False},
                         sort_keys=True))
        return 2
    worst, all_codes = 0, set()
    for path in argv[1:]:
        code, codes = check_file(path)
        worst = max(worst, code)
        all_codes.update(codes)
    print(json.dumps({"codes": sorted(all_codes), "ok": worst == 0},
                     sort_keys=True))
    return worst


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
