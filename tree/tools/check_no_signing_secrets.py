#!/usr/bin/env python3
"""O8 gate: no signing material inside the repo tree; gitignore covers it.

Pinned to the actual Majlis repo layout (review 2026-12-30):
  <repo-root>/.gitignore          (root exclusions)
  <repo-root>/tree/app/.gitignore (app exclusions)
  scan scope: <repo-root>/tree/ ONLY — toolchains/ and other root
  directories are outside scope (they hold third-party test keys).

Usage: check_no_signing_secrets.py [repo-root]   (default: ".")
Merge destination: tree/tools/check_no_signing_secrets.py, wired into
the pre-push / release gate by Leader (this lane edits no tree files).

Filename/extension scan ONLY. Candidate secret files are never opened,
read, hashed, or printed beyond their path. Exit 1 = release blocked.
"""
import os
import sys

# Every key/cert format named in templates/gitignore-signing.txt.
FORBIDDEN_SUFFIXES = (
    ".jks", ".keystore", ".p12", ".pfx", ".pem", ".key", ".cer",
    ".der", ".mobileprovision", ".p8",
)
FORBIDDEN_NAMES = {
    "key.properties", "keystore.properties", "signing.properties",
    "google-services.json", "GoogleService-Info.plist",
}
SKIP_DIRS = {".git", "node_modules", ".dart_tool", ".pub-cache",
             "__pycache__"}  # build/ scanned too (review hardening)

# Full exclusion list from templates/gitignore-signing.txt (16 patterns:
# the original 14 plus *.pem, which the scan blocked but the template
# omitted — root .gitignore already had it). Each pattern must appear
# as an exact line in BOTH gitignore files; substring hits do not count.
REQUIRED_GITIGNORE = [
    "*.jks", "*.keystore", "*.p12", "*.pfx", "*.pem", "*.key",
    "key.properties", "keystore.properties", "signing.properties",
    "*.mobileprovision", "*.cer", "*.der", "*.p8", "AuthKey_*.p8",
    "google-services.json", "GoogleService-Info.plist",
]

GITIGNORE_PATHS = (".gitignore", os.path.join("tree", "app", ".gitignore"))


def is_forbidden(name):
    if name.endswith(".example"):
        return False
    low = name.lower()
    if low in {n.lower() for n in FORBIDDEN_NAMES}:
        return True
    if low.startswith("authkey_") and low.endswith(".p8"):
        return True
    return low.endswith(FORBIDDEN_SUFFIXES)


def scan(tree):
    hits = []
    for dirpath, dirnames, filenames in os.walk(tree):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            if is_forbidden(name):
                hits.append(os.path.join(dirpath, name))
    return sorted(hits)


def gitignore_gaps(repo_root):
    gaps = []
    for rel in GITIGNORE_PATHS:
        path = os.path.join(repo_root, rel)
        lines = set()
        if os.path.isfile(path):
            with open(path, encoding="utf-8", errors="ignore") as fh:
                lines = {ln.strip() for ln in fh}
        missing = [p for p in REQUIRED_GITIGNORE if p not in lines]
        if missing:
            gaps.append((rel, missing))
    return gaps


def main(argv):
    repo_root = argv[1] if len(argv) > 1 else "."
    tree = os.path.join(repo_root, "tree")
    if not os.path.isdir(tree):
        print(f"BLOCKED no tree/ under repo root: {repo_root}")
        print("O8 GATE: FAIL")
        return 1
    hits = scan(tree)
    gaps = gitignore_gaps(repo_root)
    for hit in hits:
        print(f"BLOCKED signing material in tree: {hit}")
    for rel, missing in gaps:
        print(f"BLOCKED {rel} missing exclusions: {', '.join(missing)}")
    if hits or gaps:
        print("O8 GATE: FAIL")
        return 1
    print("O8 GATE: PASS — no signing material in tree/, "
          "root + tree/app gitignore cover all "
          f"{len(REQUIRED_GITIGNORE)} patterns")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
