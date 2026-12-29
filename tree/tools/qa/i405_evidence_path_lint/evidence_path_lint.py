#!/usr/bin/env python3
"""Fail-closed lint: evidence paths named in a delivery report must exist.

Read-only, stdlib only, no network. A path counts as an evidence path when
it appears in backticks in the report, contains no whitespace, and either
contains a "/" or ends with a known file extension. URLs, glob patterns,
and placeholders with "<" or ">" are ignored. Each named path is resolved
relative to --root (default: the current directory) and must exist and be
non-empty; text-like evidence files must also decode as UTF-8.

Exit codes: 0 = every named path is present and non-empty,
1 = violations (missing / empty / non-UTF-8 evidence, or no paths named),
2 = the check itself could not run (usage error, report missing, empty,
a directory, or not UTF-8). Output is one JSON object; the report text is
never echoed back.
"""

import argparse
import json
import re
import sys
from pathlib import Path

TEXT_EXTENSIONS = {
    ".md", ".txt", ".py", ".json", ".sha256", ".ts", ".tsx", ".js",
    ".dart", ".yaml", ".yml", ".toml", ".csv", ".arb", ".sh",
}
KNOWN_EXTENSIONS = TEXT_EXTENSIONS | {
    ".zip", ".png", ".jpg", ".jpeg", ".gif", ".pdf", ".apk", ".aab",
}
BACKTICK_RE = re.compile(r"`([^`\n]+)`")
TRAILING_PUNCT = ".,;:!?؟،؛"


def extract_paths(report_text):
    """Return de-duplicated evidence paths named in backticks, in order."""
    paths = []
    seen = set()
    for raw in BACKTICK_RE.findall(report_text):
        token = raw.strip().rstrip(TRAILING_PUNCT)
        if not token or any(ch.isspace() for ch in token):
            continue
        if "://" in token or "*" in token or "<" in token or ">" in token:
            continue
        if token.startswith(("#", "-", "@")):
            continue
        suffix = Path(token).suffix.lower()
        if "/" not in token and suffix not in KNOWN_EXTENSIONS:
            continue
        if suffix and suffix not in KNOWN_EXTENSIONS and "/" not in token:
            continue
        normalized = token[2:] if token.startswith("./") else token
        if normalized not in seen:
            seen.add(normalized)
            paths.append(normalized)
    return paths


def check_paths(paths, root):
    """Return (checked_count, violations) for paths resolved under root."""
    violations = []
    for rel in paths:
        target = root / rel
        if not target.exists():
            violations.append({"path": rel, "code": "MISSING_EVIDENCE_PATH"})
            continue
        if target.is_dir():
            if not any(target.iterdir()):
                violations.append({"path": rel, "code": "EMPTY_EVIDENCE_PATH"})
            continue
        data = target.read_bytes()
        if not data:
            violations.append({"path": rel, "code": "EMPTY_EVIDENCE_PATH"})
            continue
        if target.suffix.lower() in TEXT_EXTENSIONS:
            try:
                data.decode("utf-8")
            except UnicodeDecodeError:
                violations.append(
                    {"path": rel, "code": "EVIDENCE_NOT_UTF8"})
    return len(paths), violations


def emit(payload):
    print(json.dumps(payload, ensure_ascii=False, sort_keys=True))


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Check evidence paths named in a delivery report.")
    parser.add_argument("report", help="path to the delivery report")
    parser.add_argument("--root", default=".",
                        help="directory evidence paths resolve against")
    args = parser.parse_args(argv)

    report = Path(args.report)
    if not report.exists():
        emit({"ok": False, "code": "FILE_NOT_FOUND", "report": args.report})
        return 2
    if report.is_dir():
        emit({"ok": False, "code": "IS_DIRECTORY", "report": args.report})
        return 2
    data = report.read_bytes()
    if not data:
        emit({"ok": False, "code": "EMPTY_FILE", "report": args.report})
        return 2
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        emit({"ok": False, "code": "NOT_UTF8", "report": args.report})
        return 2

    paths = extract_paths(text)
    if not paths:
        emit({"ok": False, "code": "NO_EVIDENCE_PATHS",
              "report": args.report, "checked": 0, "violations": []})
        return 1
    checked, violations = check_paths(paths, Path(args.root))
    emit({"ok": not violations, "report": args.report,
          "checked": checked, "violations": violations})
    return 0 if not violations else 1


if __name__ == "__main__":
    sys.exit(main())
