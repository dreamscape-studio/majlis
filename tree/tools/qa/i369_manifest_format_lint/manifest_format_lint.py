#!/usr/bin/env python3
"""Lint sha256 manifest line formats (I-369).

Accepted line formats (exactly one per line):
  1. "<64-hex> <size> <name>"   -- studio manifest format
  2. "<64-hex>  <name>"         -- sha256sum -c compatible format
     ("<64-hex> *<name>", sha256sum binary mode, is also accepted)

Fail-closed: a short/non-hex hash, a malformed size, a missing or
unsafe name, a duplicate name, a blank line, or any other line shape
is a violation. An unreadable, non-UTF-8, or empty manifest is an
error, never a pass.

Exit codes: 0 = clean, 1 = violations found, 2 = error (bad input).
Read-only; Python standard library only.
"""
import re
import sys
from pathlib import Path

HASH_RE = re.compile(r"^[0-9a-fA-F]{64}$")
SIZE_RE = re.compile(r"^(0|[1-9][0-9]*)$")
# Format 1: hash SP size SP name
FMT_SIZE = re.compile(r"^(\S+) ([0-9]+) (.+)$")
# Format 2: hash SP SP name  |  hash SP *name
FMT_SHA = re.compile(r"^(\S+)(?:  | \*)(.+)$")


def check_name(name):
    """Return a violation code for an unsafe/empty name, else None."""
    if not name or name != name.strip():
        return "BAD_NAME"
    if name.startswith("/") or name.startswith("\\"):
        return "UNSAFE_NAME"
    parts = re.split(r"[/\\]", name)
    if any(p in ("", ".", "..") for p in parts):
        return "UNSAFE_NAME"
    return None


def lint_text(text):
    """Return (findings, entries). findings: list of (lineno, code)."""
    findings = []
    seen = {}
    entries = 0
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()  # single trailing newline ends the last line
    for lineno, line in enumerate(lines, 1):
        if line.endswith("\r"):
            line = line[:-1]
        if not line.strip():
            findings.append((lineno, "BLANK_LINE"))
            continue
        m = FMT_SIZE.match(line) or FMT_SHA.match(line)
        if not m:
            # Distinguish a short hash for a clearer report.
            first = line.split(" ", 1)[0]
            if re.fullmatch(r"[0-9a-fA-F]+", first) and len(first) != 64:
                findings.append((lineno, "SHORT_HASH" if len(first) < 64
                                 else "LONG_HASH"))
            else:
                findings.append((lineno, "MALFORMED_LINE"))
            continue
        digest, name = m.group(1), m.group(m.lastindex)
        if not HASH_RE.match(digest):
            if re.fullmatch(r"[0-9a-fA-F]+", digest):
                findings.append((lineno, "SHORT_HASH" if len(digest) < 64
                                 else "LONG_HASH"))
            else:
                findings.append((lineno, "NON_HEX_HASH"))
            continue
        if m.re is FMT_SIZE and not SIZE_RE.match(m.group(2)):
            findings.append((lineno, "BAD_SIZE"))
            continue
        code = check_name(name)
        if code:
            findings.append((lineno, code))
            continue
        if name in seen:
            findings.append((lineno, "DUPLICATE_NAME"))
            continue
        seen[name] = lineno
        entries += 1
    return findings, entries


def main(argv):
    if len(argv) != 2:
        print("ERROR: usage: manifest_format_lint.py <manifest>",
              file=sys.stderr)
        return 2
    path = Path(argv[1])
    try:
        raw = path.read_bytes()
    except OSError as exc:
        print(f"ERROR: cannot read {path}: {exc.strerror or exc}",
              file=sys.stderr)
        return 2
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        print(f"ERROR: {path} is not valid UTF-8", file=sys.stderr)
        return 2
    if not text.strip():
        print(f"ERROR: {path} is empty", file=sys.stderr)
        return 2
    findings, entries = lint_text(text)
    for lineno, code in findings:
        print(f"{path}:{lineno}: {code}")
    if findings:
        print(f"FAIL: {len(findings)} violation(s), {entries} valid "
              f"entr{'y' if entries == 1 else 'ies'} in {path}")
        return 1
    print(f"OK: {entries} entr{'y' if entries == 1 else 'ies'} in {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
