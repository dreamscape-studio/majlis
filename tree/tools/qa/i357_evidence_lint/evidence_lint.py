#!/usr/bin/env python3
"""Lint a delivery report for required evidence sections (Majlis QA, I-357).

Stdlib only. Each report (.md/.txt file, or a directory scanned recursively
for them) must contain all of:
  evidence   - a test/evidence marker: PASS, an n/n count, "evidence"/"دليل",
               or a result/manifest reference
  not_tested - the literal marker NOT TESTED
  reviewer   - a named reviewer: "reviewer"/"المراجع" followed on the same
               line by a name (e.g. Muse 15), or "reviewed by <name>"
Output: JSON {"files_scanned", "count", "findings":[{file, missing:[...]}]}
where count = number of files with any missing item.
Exit: 0 = all pass, 1 = missing items, 2 = bad input (fail-closed,
including an empty directory / no report files).
"""
import argparse, json, re, sys
from pathlib import Path

EVIDENCE_RE = re.compile(
    r"(\bPASS\b|\b\d+\s*/\s*\d+\b|evidence|دليل|result\.txt|MANIFEST|sha256)",
    re.I)
NOT_TESTED_RE = re.compile(r"NOT\s+TESTED")
REVIEWER_RE = re.compile(
    r"((reviewer|المراجع|مراجعة)\s*[:：]?\s*(?!(?:pending|tbd|none|later)\b)(Muse\s*\d+|Leader|[A-Z][\w\-]+)"
    r"|reviewed\s+by\s+(?!(?:pending|tbd|none|later)\b)(Muse\s*\d+|Leader|[A-Z][\w\-]+))", re.I)

def lint_text(text):
    missing = []
    if not EVIDENCE_RE.search(text):
        missing.append("evidence")
    if not NOT_TESTED_RE.search(text):
        missing.append("not_tested")
    if not REVIEWER_RE.search(text):
        missing.append("reviewer")
    return missing

def collect(paths):
    files = []
    for p in paths:
        p = Path(p)
        if not p.exists():
            raise FileNotFoundError(str(p))
        if p.is_dir():
            files.extend(sorted(q for q in p.rglob("*")
                                if q.suffix.lower() in (".md", ".txt")))
        elif p.suffix.lower() in (".md", ".txt"):
            files.append(p)
        else:
            raise ValueError(f"not a .md/.txt file or directory: {p}")
    if not files:
        raise ValueError("no report files to lint: " + ", ".join(map(str, paths)))
    return files

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="+", help="report .md/.txt files or directories")
    args = ap.parse_args(argv)
    try:
        files = collect(args.paths)
        findings = []
        for f in files:
            missing = lint_text(f.read_text(encoding="utf-8"))
            if missing:
                findings.append({"file": str(f), "missing": missing})
    except (FileNotFoundError, ValueError, UnicodeDecodeError, OSError) as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False))
        return 2
    print(json.dumps({"files_scanned": len(files), "count": len(findings),
                      "findings": findings}, ensure_ascii=False, indent=2))
    return 1 if findings else 0

if __name__ == "__main__":
    sys.exit(main())
