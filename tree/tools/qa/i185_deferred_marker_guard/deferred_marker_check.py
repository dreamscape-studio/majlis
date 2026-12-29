#!/usr/bin/env python3
"""I-185 guard: deferred-work markers must carry a numbered task reference.

Scans .dart and .md files. A line containing TODO or FIXME (whole word,
upper case) must also contain a task reference of the form I-### on the
same line. Fails closed: exit 1 naming file, line and marker for each
unreferenced marker; exit 2 for unsupported file types, missing paths,
unreadable files, or no input. Exit 0 when clean.
"""
import re
import sys
from pathlib import Path

SUPPORTED = {".dart", ".md"}
MARKER = re.compile(r"\b(TODO|FIXME)\b")
REFERENCE = re.compile(r"\bI-\d{3}\b")


def collect(paths):
    files, errors = [], []
    for raw in paths:
        p = Path(raw)
        if not p.exists():
            errors.append(f"{raw}: path does not exist")
        elif p.is_dir():
            files.extend(sorted(q for q in p.rglob("*") if q.is_file() and q.suffix in SUPPORTED))
        elif p.suffix in SUPPORTED:
            files.append(p)
        else:
            errors.append(f"{raw}: unsupported file type '{p.suffix or '(none)'}' (supported: .dart, .md)")
    return files, errors


def check_file(path):
    findings = []
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return None, f"{path}: unreadable ({exc.__class__.__name__})"
    for lineno, line in enumerate(text.splitlines(), 1):
        markers = MARKER.findall(line)
        if markers and not REFERENCE.search(line):
            for marker in markers:
                findings.append(f"{path}:{lineno}: {marker} without I-### task reference on the same line")
    return findings, None


def main(argv):
    if not argv:
        print("usage: deferred_marker_check.py <file-or-directory> [...]", file=sys.stderr)
        return 2
    files, errors = collect(argv)
    findings = []
    for f in files:
        found, error = check_file(f)
        if error:
            errors.append(error)
        else:
            findings.extend(found)
    for e in errors:
        print(f"ERROR {e}", file=sys.stderr)
    for finding in findings:
        print(finding)
    if errors:
        return 2
    if findings:
        print(f"FAIL: {len(findings)} unreferenced deferred marker(s) in {len(files)} file(s) checked")
        return 1
    print(f"OK: no unreferenced deferred markers in {len(files)} file(s) checked")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
