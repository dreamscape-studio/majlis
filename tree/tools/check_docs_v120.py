#!/usr/bin/env python3
"""Gate for documentation 1.2.0 (lane-docs2 fix, 2026-12-30).

Reads the LIVE tree, not only the lane mirror: numbers in README and
docs/VERSION-1.2.0.md are compared (structured extraction, exact int
equality — no substring matching) against a fresh measurement of
<repo-root>/tree via tree/tools/build_facts.py measure(), plus ARB key
counts, test-declaration counts and root-docs count measured here.

Usage: check_docs_v120.py <docs-root> [repo-root] [--strict-live-facts]
  docs-root: dir holding README.md + docs/VERSION-1.2.0.md
             (lane-docs2/ now; repo root after merge)
  repo-root: dir holding tree/ (default: parent of docs-root)
Merge destination: tree/tools/check_docs_v120.py, run post-merge as
  python3 tree/tools/check_docs_v120.py . . --strict-live-facts
--strict-live-facts: stale live tree/BUILD-FACTS.md is a FAIL (post-
merge mode). Lane mode prints it as a WARN naming the merge step,
because regenerating tree/BUILD-FACTS.md (+ SBOM) is Leader's merge
action; docs-vs-live-tree mismatch is a FAIL in both modes.
Fails closed: exit 1 on placeholder, missing doc, or any mismatch.
"""
import importlib.util
import json
import pathlib
import re
import sys

PLACEHOLDER = re.compile(
    r"\b(TODO|TBD|FIXME|XXX|PLACEHOLDER)\b|Lorem ipsum|\{\{[^}]+\}\}", re.I)


def measure_live(repo):
    tree = repo / "tree"
    spec = importlib.util.spec_from_file_location(
        "build_facts", tree / "tools" / "build_facts.py")
    bf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bf)
    facts = bf.measure(str(tree))
    facts["_render"] = bf.render(facts)
    arbs = sorted((tree / "app/lib/l10n/arb").glob("*.arb"))
    key_counts = {len([k for k in json.loads(p.read_text())
                        if not k.startswith("@")]) for p in arbs}
    facts["arb_keys"] = key_counts.pop() if len(key_counts) == 1 else -1
    facts["arb_keys_total"] = facts["arb_keys"] * len(arbs)
    facts["root_docs"] = len(list((repo / "docs").glob("*.md")))

    def decl(root, pats, exts):
        n = used = 0
        for p in sorted(pathlib.Path(root).rglob("*")):
            if p.suffix not in exts or "node_modules" in p.parts:
                continue
            c = sum(len(re.findall(pat, p.read_text(errors="ignore")))
                    for pat in pats)
            if c:
                used += 1
                n += c
        return n, used

    facts["app_decl"], facts["app_decl_files"] = decl(
        tree / "app/test", [r"\btestWidgets\s*\(", r"(?<!\w)test\s*\("],
        {".dart"})
    for name in ("relay", "connectors", "e2ee"):
        facts[f"{name}_decl"], facts[f"{name}_decl_files"] = decl(
            tree / name, [r"\btest\s*\(", r"\bit\s*\("],
            {".ts", ".js", ".mjs"})
    facts["rust_decl"], facts["rust_decl_files"] = decl(
        tree / "core-rust", [r"#\[test\]"], {".rs"})
    facts["total_decl"] = sum(facts[f"{n}_decl"] for n in
                              ("app", "relay", "connectors", "e2ee",
                               "rust"))
    return facts


# VERSION-1.2.0.md table row label -> facts key (first int in value cell)
VERSION_ROWS = {
    "Tree files": "files", "Dart lib files": "dart_lib",
    "Dart test files": "dart_test", "ARB locales": "arb_locales",
    "ARB keys per locale": "arb_keys", "QA slices": "qa_slices",
    "Relay TypeScript source files": "relay_ts",
    "Tree docs": "docs_md", "Root docs": "root_docs",
    "App test declarations": "app_decl",
    "Relay test declarations": "relay_decl",
    "Connectors test declarations": "connectors_decl",
    "E2EE test declarations": "e2ee_decl",
    "Core-rust test declarations": "rust_decl",
    "Total test declarations above": "total_decl",
}


def main(argv):
    strict = "--strict-live-facts" in argv
    args = [a for a in argv[1:] if not a.startswith("--")]
    if not args:
        print("FAIL: usage check_docs_v120.py <docs-root> [repo-root]")
        return 1
    docs_root = pathlib.Path(args[0]).resolve()
    repo = pathlib.Path(args[1]).resolve() if len(args) > 1 \
        else docs_root.parent
    errors, warns = [], []
    docs = {}
    for rel in ("README.md", "docs/VERSION-1.2.0.md"):
        p = docs_root / rel
        if not p.is_file():
            errors.append(f"missing {rel}")
        else:
            docs[rel] = p.read_text()
    if errors:
        print("FAIL"); [print(" -", e) for e in errors]; return 1
    for rel, text in docs.items():
        for hit in PLACEHOLDER.finditer(text):
            errors.append(f"{rel}: placeholder {hit.group(0)!r}")
        if "1.2.0" not in text:
            errors.append(f"{rel}: documentation version 1.2.0 missing")
    facts = measure_live(repo)
    version = docs["docs/VERSION-1.2.0.md"]
    for label, key in VERSION_ROWS.items():
        m = re.search(rf"^\| {re.escape(label)} \| (\d+)", version, re.M)
        if not m:
            errors.append(f"VERSION row missing: {label}")
        elif int(m.group(1)) != facts[key]:
            errors.append(f"VERSION {label}: docs={m.group(1)} "
                          f"live-tree={facts[key]}")
    m = re.search(r"^\| BUILD-FACTS fingerprint \| ([0-9a-f]{64})",
                  version, re.M)
    if not m:
        errors.append("VERSION fingerprint row missing/malformed")
    elif m.group(1) != facts["fingerprint"]:
        errors.append(f"VERSION fingerprint stale: docs={m.group(1)[:12]}…"
                      f" live-tree={facts['fingerprint'][:12]}…")
    readme = docs["README.md"]
    for label, key in (("Tree files (BUILD-FACTS scope)", "files"),
                       ("Dart lib files", "dart_lib"),
                       ("Dart test files", "dart_test")):
        m = re.search(rf"{re.escape(label)}: (\d+)", readme)
        if not m:
            errors.append(f"README line missing: {label}")
        elif int(m.group(1)) != facts[key]:
            errors.append(f"README {label}: docs={m.group(1)} "
                          f"live-tree={facts[key]}")
    if facts["fingerprint"] not in readme:
        errors.append("README fingerprint not stated / stale")
    mirror = docs_root / "tree" / "BUILD-FACTS.md"
    if mirror.is_file() and mirror.read_text() != facts["_render"]:
        errors.append("lane mirror tree/BUILD-FACTS.md stale vs live tree")
    live_facts = repo / "tree" / "BUILD-FACTS.md"
    if not live_facts.is_file() or \
            live_facts.read_text() != facts["_render"]:
        msg = ("live tree/BUILD-FACTS.md stale vs live tree — Leader "
               "regenerates it (and SBOM) at merge")
        (errors if strict else warns).append(msg)
    for w in warns:
        print("WARN:", w)
    if errors:
        print("FAIL"); [print(" -", e) for e in errors]; return 1
    print(f"PASS: docs 1.2.0 match live tree at {repo} "
          f"(files={facts['files']}, fingerprint="
          f"{facts['fingerprint'][:12]}…, {len(VERSION_ROWS)} VERSION "
          "rows + README lines exact, no placeholders)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
