#!/usr/bin/env python3
"""I-535 guard: validate Knowledge file-deletion receipts (JSON).

A receipt proves a Knowledge file was deleted only when it names the task,
group, file id/name, size and SHA-256 before deletion, a named deleter, a
timezone-aware deletion time, a reason, and post-deletion verification
(listing checked, file absent, checked at/after deletion, evidence seq).
Exit 0 = valid, 1 = validation errors, 2 = usage/IO/parse error.
"""
import json
import re
import sys
import unicodedata
from datetime import datetime, timezone

TASK_RE = re.compile(r"^I-\d+$")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
PLACEHOLDERS = {
    "", "*", "**", "-", "?", "n/a", "na", "none", "null", "tbd", "todo",
    "unknown", "unknown person", "anonymous", "someone", "somebody",
    "someone other", "somebody other", "someone else", "somebody else",
    "anyone", "anybody", "other", "other person", "غير معروف", "مجهول",
    "شخص آخر", "شخص اخر", "أي شخص", "اي شخص", "أحد ما", "احد ما",
    "لا أحد", "لا احد", "ايا", "اي واحد", "اي حد",
}
FORBIDDEN_TRUE = ("pass", "merged", "closed", "self_closed", "overall_pass")


def parse_time(value):
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None else None


# Arabic vowel marks / tatweel carry no identity: "أيًّا" is still "ايا".
_ARABIC_MARKS = {chr(c) for c in range(0x064B, 0x0653)} | {"\u0670", "\u0640"}
_ALEF = {"\u0622": "\u0627", "\u0623": "\u0627", "\u0625": "\u0627"}


def _strip_format(value):
    """Drop Unicode format chars (Cf: ZWSP, BOM, ZWNJ/ZWJ, ...) and marks."""
    return "".join(
        _ALEF.get(ch, ch) for ch in value
        if unicodedata.category(ch) != "Cf" and ch not in _ARABIC_MARKS)


def normalized(value):
    text = " ".join(_strip_format(value).strip().lower().split())
    # A placeholder wrapped in punctuation/symbols is still a placeholder:
    # "anyone,", "(unknown)", "TBD," and "\u200b*" all reduce to the bare word.
    while text and (text[0].isspace()
                    or unicodedata.category(text[0])[0] in "PS"):
        text = text[1:]
    while text and (text[-1].isspace()
                    or unicodedata.category(text[-1])[0] in "PS"):
        text = text[:-1]
    return text


def canonical_id(value):
    """Identity for duplicate checks: surrounding space/format is not identity."""
    return _strip_format(value).strip()


def is_placeholder(value):
    return not isinstance(value, str) or normalized(value) in PLACEHOLDERS


def check_receipt(receipt, idx, errors, now):
    prefix = f"receipt[{idx}]"
    if not isinstance(receipt, dict):
        errors.append(f"{prefix}: not an object")
        return
    if not TASK_RE.match(str(receipt.get("task", ""))):
        errors.append(f"{prefix}: task must match I-<number>")
    for field in ("group_id", "file_id", "file_name", "deleted_by", "reason"):
        if is_placeholder(receipt.get(field)):
            errors.append(f"{prefix}: {field} missing or placeholder")

    name = receipt.get("file_name")
    if isinstance(name, str):
        stripped = name.strip()
        if "/" in name or "\\" in name:
            errors.append(f"{prefix}: file_name must be a bare name, no path")
        if stripped in {".", ".."} or (stripped and set(stripped) <= {".", "*"}):
            errors.append(f"{prefix}: file_name missing or placeholder")

    size = receipt.get("bytes_before")
    if not isinstance(size, int) or isinstance(size, bool) or size <= 0:
        errors.append(f"{prefix}: bytes_before must be a positive integer")
    if not SHA_RE.match(str(receipt.get("sha256_before", ""))):
        errors.append(f"{prefix}: sha256_before must be 64 lowercase hex")

    deleted = parse_time(receipt.get("deleted_at"))
    if deleted is None:
        errors.append(f"{prefix}: deleted_at must be ISO-8601 with timezone")
    elif deleted > now:
        errors.append(f"{prefix}: deleted_at is in the future")

    verification = receipt.get("verification")
    if not isinstance(verification, dict):
        errors.append(f"{prefix}: verification object required")
        verification = {}
    if verification.get("listing_checked") is not True:
        errors.append(f"{prefix}: verification.listing_checked must be true")
    if verification.get("absent_after") is not True:
        errors.append(f"{prefix}: verification.absent_after must be true")

    checked = parse_time(verification.get("checked_at"))
    if checked is None:
        errors.append(
            f"{prefix}: verification.checked_at must be ISO-8601 with timezone")
    else:
        if deleted is not None and checked < deleted:
            errors.append(f"{prefix}: verification.checked_at precedes deleted_at")
        if checked > now:
            errors.append(f"{prefix}: verification.checked_at is in the future")

    seq = verification.get("evidence_seq")
    if not isinstance(seq, int) or isinstance(seq, bool) or seq <= 0:
        errors.append(
            f"{prefix}: verification.evidence_seq must be a positive integer")
    for field in FORBIDDEN_TRUE:
        if receipt.get(field) is True:
            errors.append(
                f"{prefix}: {field}=true is a closure claim a receipt cannot make")


def extract_receipts(data):
    """Return receipts, raising ValueError for a malformed container."""
    if isinstance(data, dict) and "receipts" in data:
        receipts = data["receipts"]
        if not isinstance(receipts, list):
            raise ValueError("receipts must be a list")
        return receipts
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        return [data]
    raise ValueError(
        "top level must be a receipt object, a list, or {receipts: [...]}")


def validate(data, now=None):
    if now is None:
        now = datetime.now(timezone.utc)
    try:
        receipts = extract_receipts(data)
    except ValueError as exc:
        return [str(exc)]
    if not receipts:
        return ["receipts must be a non-empty list"]

    errors, seen = [], {}
    for idx, receipt in enumerate(receipts):
        check_receipt(receipt, idx, errors, now)
        if isinstance(receipt, dict) and isinstance(receipt.get("file_id"), str):
            file_id = canonical_id(receipt["file_id"])
            if file_id and file_id in seen:
                errors.append(
                    f"receipt[{idx}]: duplicate file_id also in "
                    f"receipt[{seen[file_id]}]")
            if file_id:
                seen[file_id] = idx
    return errors


def main(argv):
    if len(argv) != 2:
        print("usage: verify_delete_receipt.py <receipt.json>", file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as handle:
            data = json.load(handle)
        receipts = extract_receipts(data)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        print(f"error: cannot read/parse {argv[1]}: {exc}", file=sys.stderr)
        return 2

    errors = validate(data)
    for error in errors:
        print(f"ERROR {error}")
    print(f"receipts={len(receipts)} errors={len(errors)}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
