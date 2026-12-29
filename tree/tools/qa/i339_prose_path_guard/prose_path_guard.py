#!/usr/bin/env python3
"""I-339 R1: expand link checking to prose ~/workspace/... paths in docs.

Extracts prose paths of the form ~/workspace/... (counted once per
occurrence), strips trailing sentence punctuation (Latin and Arabic),
classifies placeholders (*, <name>, ... segments), and checks existence
under a given home root, fail-closed: the fully resolved candidate
(symlinks and .. resolved) must stay inside the resolved ~/workspace,
otherwise it is escapes_workspace, never exists_here. A path missing
under *this* home is missing_here, never proven broken on another
machine: prose ~/ paths are machine-local.
Exit codes: 0 = clean, 1 = missing_here or escapes_workspace, 2 = bad input.
"""
import argparse, json, re, sys
from pathlib import Path

# < and > stay in the match so <name> placeholders are seen, not dropped;
# clean() removes an unbalanced trailing > (autolink closer).
PATH_RE = re.compile(r"~/workspace/[^\s`\"'\)\]\}|]+")
TRAILING = ".,;:!?،؛؟…"
PLACEHOLDER_CHARS = set("*…<>")

def clean(raw: str) -> str:
    p = raw
    # A trailing /... is a placeholder segment, not sentence punctuation:
    # protect it from the trailing-punctuation strip.
    placeholder_tail = p.endswith("/...")
    if not placeholder_tail:
        p = p.rstrip(TRAILING)
    while p.endswith(">") and p.count(">") > p.count("<"):
        p = p[:-1].rstrip(TRAILING)
    while p.endswith(")") and p.count(")") > p.count("("):
        p = p[:-1].rstrip(TRAILING)
    return p

def classify(path: str, home: Path) -> str:
    segments = path.split("/")
    if (any(c in PLACEHOLDER_CHARS for c in path)
            or "..." in segments):
        return "placeholder"
    rel = path[2:]  # strip ~/
    root = (home / "workspace").resolve()
    candidate = (home / rel).resolve()
    if candidate != root and root not in candidate.parents:
        return "escapes_workspace"
    return "exists_here" if candidate.exists() else "missing_here"

def scan_text(text: str, home: Path):
    out = []
    for i, line in enumerate(text.splitlines(), 1):
        for m in PATH_RE.finditer(line):
            p = clean(m.group(0))
            if p in ("~/workspace", "~/workspace/"):
                continue
            out.append({"line": i, "path": p, "status": classify(p, home)})
    return out

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--home", default=str(Path.home()))
    a = ap.parse_args(argv)
    home = Path(a.home)
    if not home.is_dir():
        print(json.dumps({"error": "home not a directory"})); return 2
    report = {}
    missing = 0
    for f in a.files:
        p = Path(f)
        if not p.is_file():
            print(json.dumps({"error": f"not a file: {f}"})); return 2
        hits = scan_text(p.read_text(encoding="utf-8", errors="replace"), home)
        uniq = {}
        for h in hits:
            uniq.setdefault(h["path"], h["status"])
        counts = {}
        for s in uniq.values():
            counts[s] = counts.get(s, 0) + 1
        missing += counts.get("missing_here", 0) + counts.get("escapes_workspace", 0)
        report[f] = {"occurrences": len(hits), "unique": len(uniq),
                     "unique_by_status": counts,
                     "missing_here": sorted(k for k, v in uniq.items() if v == "missing_here"),
                     "escapes_workspace": sorted(k for k, v in uniq.items() if v == "escapes_workspace"),
                     "placeholder": sorted(k for k, v in uniq.items() if v == "placeholder")}
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return 1 if missing else 0

if __name__ == "__main__":
    sys.exit(main())
