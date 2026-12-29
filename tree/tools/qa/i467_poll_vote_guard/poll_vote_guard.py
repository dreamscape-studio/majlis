#!/usr/bin/env python3
"""I-467 Majlis poll-vote integrity guard (stdlib, read-only).

A poll snapshot is accepted only when the poll and at least two options
are explicit (no placeholders/wildcards/duplicates), a timezone-aware
closing time is declared, every vote names an explicit voter and an
existing option at a timezone-aware time not after closing (boundary
allowed), each voter has one effective vote unless a change is both
allowed and declared on the later vote, declared total/counts match the
effective votes, and no literal secret appears. Fails closed; checks
receipts only, casts/changes no vote.
Output JSON codes only; input never echoed, secrets never printed.
Exit: 0 clean, 1 violations, 2 unreadable/invalid input (dominates).
"""
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

PLACEHOLDERS = {"", "tbd", "todo", "none", "null", "n/a", "unknown",
                "placeholder", "example", "changeme"}
WILDCARD = {"*", "all", "any", "everything", "wildcard"}
SECRET_FIELDS = {"token", "secret", "password", "apikey", "privatekey",
                 "accesstoken", "refreshtoken", "auth", "authorization",
                 "clientsecret"}
SECRET_PLACEHOLDERS = {"", "redacted", "[redacted]", "<redacted>", "placeholder",
                       "example", "changeme", "none", "null", "***"}
SECRET_PATTERNS = [
    re.compile(r"Bearer\s+[A-Za-z0-9._\-]{8,}", re.I),
    re.compile(r"\bsk-[A-Za-z0-9_\-]{8,}"),
    re.compile(r"\bghp_[A-Za-z0-9]{8,}"),
    re.compile(r"(?i)\b(token|secret|password|api[_-]?key|private[_-]?key)\s*[:=]\s*\S+"),
]


def _placeholder(value):
    return not isinstance(value, str) or value.strip().lower() in PLACEHOLDERS


def _not_explicit(value):
    return value.strip().lower() in WILDCARD or "*" in value


def _parse_ts(value):
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip()
    if text.endswith(("Z", "z")):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    return dt if dt.tzinfo is not None and dt.utcoffset() is not None else None


def _has_secret(node):
    if isinstance(node, dict):
        for key, value in node.items():
            norm = re.sub(r"[^a-z0-9]", "", key.lower()) if isinstance(key, str) else ""
            if (norm in SECRET_FIELDS and value not in (None, "", [], {})
                    and not (isinstance(value, str)
                             and value.strip().lower() in SECRET_PLACEHOLDERS)):
                return True
            if _has_secret(value):
                return True
        return False
    if isinstance(node, list):
        return any(_has_secret(x) for x in node)
    if isinstance(node, str):
        return (node.strip().lower() not in SECRET_PLACEHOLDERS
                and any(p.search(node) for p in SECRET_PATTERNS))
    return False


def check_document(doc):
    if not isinstance(doc, dict):
        return ["MISSING_VOTES"]
    codes = set()
    if _has_secret(doc):
        codes.add("SECRET_LITERAL")
    poll = doc.get("poll_id") or doc.get("poll")
    if _placeholder(poll):
        codes.add("POLL_ID_NOT_EXPLICIT" if isinstance(poll, str) and poll.strip()
                  else "POLL_WITHOUT_ID")
    elif _not_explicit(poll):
        codes.add("POLL_ID_NOT_EXPLICIT")
    options = doc.get("options")
    option_set = set()
    if not isinstance(options, list) or len(options) < 2:
        codes.add("POLL_WITHOUT_OPTIONS")
        options = options if isinstance(options, list) else []
    for option in options:
        if _placeholder(option) or _not_explicit(option):
            codes.add("OPTION_NOT_EXPLICIT")
        elif option.strip() in option_set:
            codes.add("DUPLICATE_OPTION")
        else:
            option_set.add(option.strip())
    closes_raw = doc.get("closes_at") or doc.get("close_at")
    closes = None
    if not closes_raw:
        codes.add("MISSING_CLOSE")
    else:
        closes = _parse_ts(closes_raw)
        if closes is None:
            codes.add("INVALID_TIMESTAMP")
    allow_change = doc.get("allow_vote_change") is True
    votes = doc.get("votes")
    if not isinstance(votes, list):
        codes.add("MISSING_VOTES")
        votes = []
    effective = {}
    counted = []
    for vote in votes:
        if not isinstance(vote, dict):
            codes.update({"VOTE_WITHOUT_VOTER", "VOTE_WITHOUT_OPTION"})
            continue
        voter = vote.get("voter_id") or vote.get("voter")
        option = vote.get("option_id") or vote.get("option")
        voter_ok = option_ok = False
        if _placeholder(voter):
            codes.add("VOTER_NOT_EXPLICIT" if isinstance(voter, str) and voter.strip()
                      else "VOTE_WITHOUT_VOTER")
        elif _not_explicit(voter):
            codes.add("VOTER_NOT_EXPLICIT")
        else:
            voter_ok = True
        if _placeholder(option):
            codes.add("VOTE_WITHOUT_OPTION")
        elif option_set and option.strip() not in option_set:
            codes.add("OPTION_NOT_FOUND")
            option_ok = True
        else:
            option_ok = True
        voted_raw = vote.get("voted_at") or vote.get("timestamp")
        if not voted_raw:
            codes.add("MISSING_TIMESTAMP")
        else:
            voted = _parse_ts(voted_raw)
            if voted is None:
                codes.add("INVALID_TIMESTAMP")
            elif closes is not None and voted > closes:
                codes.add("VOTE_AFTER_CLOSE")
        if voter_ok and option_ok:
            key = voter.strip()
            if key in effective:
                if allow_change and vote.get("changed") is True:
                    effective[key] = option.strip()
                else:
                    codes.add("DUPLICATE_VOTER")
                    counted.append(option.strip())
            else:
                effective[key] = option.strip()
    effective_options = list(effective.values()) + counted
    declared_total = doc.get("declared_total", doc.get("total"))
    if declared_total is not None and (not isinstance(declared_total, int)
            or isinstance(declared_total, bool)
            or declared_total != len(effective_options)):
        codes.add("POLL_TOTAL_MISMATCH")
    declared_counts = doc.get("declared_counts", doc.get("counts"))
    if declared_counts is not None:
        if (not isinstance(declared_counts, dict)
                or any(not isinstance(v, int) or isinstance(v, bool)
                       for v in declared_counts.values())
                or declared_counts != dict(Counter(effective_options))):
            codes.add("POLL_COUNTS_MISMATCH")
    return sorted(codes)


def _no_dupes(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate key")
        obj[key] = value
    return obj


def check_file(path):
    try:
        text = Path(path).read_bytes().decode("utf-8")
        if not text.strip():
            return 2, ["UNREADABLE_INPUT"]
        doc = json.loads(text, object_pairs_hook=_no_dupes)
    except (OSError, UnicodeDecodeError, ValueError):
        return 2, ["UNREADABLE_INPUT"]
    codes = check_document(doc)
    return (1 if codes else 0), codes


def main(argv):
    if len(argv) < 2:
        print(json.dumps({"codes": ["UNREADABLE_INPUT"], "ok": False}, sort_keys=True))
        return 2
    worst, all_codes = 0, set()
    for path in argv[1:]:
        code, codes = check_file(path)
        worst = max(worst, code)
        all_codes.update(codes)
    print(json.dumps({"codes": sorted(all_codes), "ok": worst == 0}, sort_keys=True))
    return worst


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
