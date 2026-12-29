#!/usr/bin/env python3
"""I-567 manifest format guard (Python stdlib only, read-only).

Detects checksum-manifest lines that break `sha256sum -c`, above all
the extra size field seen in studio manifests:

    <sha256> 1234 path/to/file.txt      <- size field: sha256sum
                                            reads "1234 path/to/file.txt"
                                            as the filename and fails
    <sha256>  path/to/file.txt          <- clean (two spaces)
    <sha256> *path/to/file.txt          <- clean (binary marker)

Also flags invalid/short hashes, missing filenames, lines that are
not checksum lines at all, and manifests with no entries. Blank
lines and `#` comments are ignored. Filenames may contain spaces;
a filename whose first word is purely numeric followed by more
words is reported as an extra size field (documented heuristic:
that is exactly the planted studio pattern).

Exit codes: 0 clean, 1 findings, 2 unreadable input.
"""

import re
import sys
from pathlib import Path

HASH_RE = re.compile(r"^[0-9a-fA-F]{64}$")
SIZE_WORDS = {"bytes", "byte", "بايت"}


def check_line(raw):
    """Return a finding code for one manifest line, or None if clean."""
    line = raw.rstrip("\r\n")
    if not line.strip() or line.lstrip().startswith("#"):
        return None
    escaped = line.startswith("\\")
    if escaped:
        line = line[1:]
    parts = line.split(None, 1)
    if len(parts) < 2:
        return "MISSING_FILENAME" if HASH_RE.match(parts[0]) else "MALFORMED_LINE"
    digest, rest = parts
    if not HASH_RE.match(digest):
        return "INVALID_HASH"
    # Strip the GNU mode marker: rest starts with ' ' (text) or '*'
    # (binary) when the separator was exactly "<hash> " + marker.
    filename = rest[1:] if rest[:1] in (" ", "*") else rest
    if not filename.strip():
        return "MISSING_FILENAME"
    words = filename.split()
    if len(words) >= 2 and words[0].isdigit():
        return "EXTRA_SIZE_FIELD"
    if len(words) >= 3 and words[0].isdigit() and words[1].lower() in SIZE_WORDS:
        return "EXTRA_SIZE_FIELD"
    return None


def check(text):
    """Return (exit_code, [messages]) for manifest text."""
    findings = []
    entries = 0
    for number, raw in enumerate(text.splitlines(), 1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        entries += 1
        code = check_line(raw)
        if code:
            findings.append(f"line={number} {code}")
    if entries == 0:
        return 1, ["EMPTY_MANIFEST"]
    if findings:
        return 1, findings
    return 0, [f"OK manifest_guard entries={entries}"]


def main(argv):
    if len(argv) != 2:
        print("usage: manifest_guard.py <manifest>", file=sys.stderr)
        return 2
    try:
        text = Path(argv[1]).read_text(encoding="utf-8", errors="strict")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"UNREADABLE {argv[1]}: {exc.__class__.__name__}", file=sys.stderr)
        return 2
    code, messages = check(text)
    for message in messages:
        print(message)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
