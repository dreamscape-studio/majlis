#!/usr/bin/env python3
"""Read-only guard for the agent-invite expiry contract (I-424).

Input: one JSON object {"now": "<ISO-8601>", "invites": [ ... ]}.
Each invite is an object with:
  status:     "pending" | "used" | "revoked" | "expired"
  expires_at: ISO-8601 timestamp (required; absence fails closed)
  decision:   "accepted" | "rejected" | "pending"
  used_at / revoked_at: optional ISO-8601 timestamps
  token / secret / api_key / password / private_key: optional; only
      declared placeholders (<redacted>, redacted, ${...}, "") are allowed

An expired, already-used, or revoked invite must never be accepted.
Findings are reported as codes with the invite index only; secret
values are never printed. Exit 0 clean, 1 findings, 2 usage/input error.
"""
import json
import re
import sys
from datetime import datetime, timezone

SECRET_FIELDS = {"token", "secret", "api_key", "password", "private_key"}
PLACEHOLDERS = {"", "redacted", "<redacted>"}
SECRET_PATTERNS = [
    re.compile(r"Bearer\s+[A-Za-z0-9._\-]{8,}"),
    re.compile(r"\bsk-[A-Za-z0-9]{8,}"),
    re.compile(r"\bghp_[A-Za-z0-9]{8,}"),
]
STATUSES = {"pending", "used", "revoked", "expired"}
DECISIONS = {"accepted", "rejected", "pending"}


def parse_ts(value):
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip().replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def is_placeholder(value):
    return isinstance(value, str) and (
        value.strip().lower() in PLACEHOLDERS
        or (value.strip().startswith("${") and value.strip().endswith("}"))
    )


def scan_secrets(node, findings, index):
    if isinstance(node, dict):
        for key, value in node.items():
            if key.lower() in SECRET_FIELDS and isinstance(value, str) \
                    and not is_placeholder(value):
                findings.append((index, "SECRET_LITERAL"))
            else:
                scan_secrets(value, findings, index)
    elif isinstance(node, list):
        for item in node:
            scan_secrets(item, findings, index)
    elif isinstance(node, str):
        if any(p.search(node) for p in SECRET_PATTERNS):
            findings.append((index, "SECRET_LITERAL"))


def check(data):
    findings = []
    now = parse_ts(data.get("now"))
    if now is None or not isinstance(data.get("invites"), list):
        return None
    for index, invite in enumerate(data["invites"]):
        if not isinstance(invite, dict):
            findings.append((index, "INVITE_MALFORMED"))
            continue
        scan_secrets(invite, findings, index)
        status = invite.get("status")
        decision = invite.get("decision")
        if status not in STATUSES:
            findings.append((index, "UNKNOWN_INVITE_STATUS"))
        if decision not in DECISIONS:
            findings.append((index, "INVITE_MALFORMED"))
            continue
        expires = parse_ts(invite.get("expires_at"))
        if expires is None:
            findings.append((index, "MISSING_EXPIRY"))
        if decision != "accepted":
            continue
        if expires is not None and expires <= now:
            findings.append((index, "EXPIRED_INVITE_ACCEPTED"))
        if status == "expired":
            findings.append((index, "EXPIRED_INVITE_ACCEPTED"))
        if status == "used" or invite.get("used_at"):
            findings.append((index, "USED_INVITE_ACCEPTED"))
        if status == "revoked" or invite.get("revoked_at"):
            findings.append((index, "REVOKED_INVITE_ACCEPTED"))
    # de-duplicate, keep order
    seen, out = set(), []
    for item in findings:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out


def main(argv):
    if len(argv) != 2:
        print(json.dumps({"error": "usage: agent_invite_expiry_guard.py <file.json>"}))
        return 2
    try:
        with open(argv[1], encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        print(json.dumps({"error": "unreadable_input"}))
        return 2
    if not isinstance(data, dict):
        print(json.dumps({"error": "unreadable_input"}))
        return 2
    findings = check(data)
    if findings is None:
        print(json.dumps({"error": "unreadable_input"}))
        return 2
    print(json.dumps({
        "ok": not findings,
        "findings": [{"index": i, "code": c} for i, c in findings],
    }))
    return 0 if not findings else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
