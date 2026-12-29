#!/usr/bin/env python3
"""I-507: exclusive-path scope guard for manifest/ZIP entries.

Read-only guard over delivery reports / manifests (checked together).
The report must declare its exclusive path, e.g.
  Exclusive path `tree/tools/qa/i507_exclusive_path_scope/` only.
  مسار حصري tree/tools/qa/i507_exclusive_path_scope/ فقط.
Every path entry named in the input (JSON "path" values, ZIP-entry
lines, or bare tree/... paths) must stay inside that declared path.
It fails closed (exit 1) when:
  * no exclusive path is declared (MISSING_EXCLUSIVE_PATH), or
  * an entry contains a `..` component (PATH_TRAVERSAL), or
  * an entry is absolute or outside the declared path
    (OUTSIDE_EXCLUSIVE_PATH), or
  * no entries are named at all (MISSING_ENTRIES), or
  * no delivery/manifest marker appears (NO_DELIVERY_OR_MANIFEST).
The declared path itself, repeated, is not an entry violation.
JSON string escapes in "path" values are decoded before checking,
so a unicode-escaped dot-dot component cannot hide traversal.
The declaration must be genuine: a negated declaration, or one
appearing only inside a code fence or an HTML comment, does not
count (English and Arabic). Fence/comment stripping applies to
the declaration only: entries are read from the full text, so a
planted or traversal entry hidden in a fence or comment still
fails. An unclosed fence or comment hides everything to the end
of the file for declaration purposes. Paths named only as a
declaration value (genuine, negated, or hidden example) are not
entries.
Unreadable, missing, empty, or non-UTF-8 input exits 2, no traceback.
"""
import json
import re
import sys
from pathlib import Path, PurePosixPath

DECLARED = [
    re.compile(r"(?i)exclusive[_\s-]*path\s*(?:[:=]\s*`?|\s+`)([A-Za-z0-9_.\-/]+/?)`?"),
    re.compile(r"(?i)exclusive[_\s-]*path\s+((?:tree|staging)/[A-Za-z0-9_.\-/]+/?)"),
    re.compile(r"(?:مسار\s+حصري|المسار\s+الحصري)\s*(?:[:=]\s*`?|\s+`)?((?:tree|staging)/[A-Za-z0-9_.\-/]+/?)`?"),
]
JSON_PATH = re.compile(r'"path"\s*:\s*"([^"]+)"')
BARE_PATH = re.compile(r"(?<![A-Za-z0-9_.\-/])((?:tree|staging)/[A-Za-z0-9_.\-/]+)")
MARKER = re.compile(r"تسليم|مانيفست|(?i:\bdelivery\b|\bmanifest\b)")
FENCE_LINE = re.compile(r"^[ \t]*(```|~~~)")
HTML_COMMENT = re.compile(r"(?s)<!--.*?(?:-->|\Z)")
NEG_BEFORE = re.compile(
    r"(?i)\b(?:no|not|never|without)\b"
    r"|(?:^|[\s\"'(«])(?:بلا|لا|لم|ليس|ليست|دون|غير)(?=\s|$)")
NEG_AFTER = re.compile(
    r"(?i)\b(?:not|never)\s+(?:declared|specified|given)\b"
    r"|غير\s+معلن|لم\s+يُعلن|ليس\s+معلنًا")


def normalise(raw):
    raw = raw.strip().strip("`'\"،,;").replace("\\", "/")
    return raw


def decode_json_string(raw):
    try:
        return json.loads('"' + raw + '"')
    except (ValueError, UnicodeDecodeError):
        return raw


def strip_hidden(text):
    """Remove fenced blocks and HTML comments for declaration
    purposes only. An unclosed fence or comment removes everything
    to the end of the file."""
    kept, fence = [], None
    for line in text.splitlines(keepends=True):
        m = FENCE_LINE.match(line)
        if fence is None and m:
            fence = m.group(1)
            continue
        if fence is not None:
            if m and m.group(1) == fence:
                fence = None
            continue
        kept.append(line)
    return HTML_COMMENT.sub("", "".join(kept))


def declaration_values(text):
    values = set()
    for pat in DECLARED:
        for m in pat.finditer(text):
            values.add(normalise(m.group(1)).rstrip("/"))
    return values


def entries_of(text, declared):
    # Entries come from the full text: hiding a planted or
    # traversal entry in a fence or comment does not exempt it.
    # Only paths named as a declaration value are not entries.
    exempt = declaration_values(text) | {declared.rstrip("/")}
    out = []
    for m in JSON_PATH.finditer(text):
        out.append(normalise(decode_json_string(m.group(1))))
    for m in BARE_PATH.finditer(text):
        out.append(normalise(m.group(1).rstrip(".")))
    return [e for e in out if e.rstrip("/") not in exempt]


def check(texts):
    joined = "\n".join(texts)
    if not MARKER.search(joined):
        return ["NO_DELIVERY_OR_MANIFEST"]
    # A declaration inside a code fence or HTML comment, or a
    # negated declaration, is not a genuine declaration.
    visible = strip_hidden(joined)
    declared = None
    matches = []
    for pat in DECLARED:
        matches.extend(pat.finditer(visible))
    for m in sorted(matches, key=lambda m: m.start()):
        clause_start = max(visible.rfind(c, 0, m.start())
                           for c in "\n.;؛") + 1
        ends = [visible.find(c, m.end()) for c in "\n.;؛"]
        ends = [e for e in ends if e != -1]
        clause_end = min(ends) if ends else len(visible)
        if NEG_BEFORE.search(visible[clause_start:m.start()]):
            continue
        if NEG_AFTER.search(visible[m.end():clause_end]):
            continue
        declared = normalise(m.group(1))
        break
    if not declared or declared in ("/", ".", ".."):
        return ["MISSING_EXCLUSIVE_PATH"]
    if ".." in PurePosixPath(declared).parts:
        return ["PATH_TRAVERSAL"]
    prefix = declared.rstrip("/") + "/"
    entries = entries_of(joined, declared)
    if not entries:
        return ["MISSING_ENTRIES"]
    codes = []
    for entry in entries:
        parts = PurePosixPath(entry).parts
        if ".." in parts:
            codes.append("PATH_TRAVERSAL")
        elif entry.startswith("/") or re.match(r"^[A-Za-z]:", entry):
            codes.append("OUTSIDE_EXCLUSIVE_PATH")
        elif not (entry == declared.rstrip("/") or entry.startswith(prefix)):
            codes.append("OUTSIDE_EXCLUSIVE_PATH")
    seen, out = set(), []
    for c in codes:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out


def main(argv):
    if not argv:
        print("ERROR: no input files", file=sys.stderr)
        return 2
    texts = []
    for name in argv:
        path = Path(name)
        try:
            raw = path.read_bytes()
        except OSError:
            print(f"{name}: ERROR unreadable", file=sys.stderr)
            return 2
        if not raw.strip():
            print(f"{name}: ERROR empty", file=sys.stderr)
            return 2
        try:
            texts.append(raw.decode("utf-8"))
        except UnicodeDecodeError:
            print(f"{name}: ERROR not utf-8", file=sys.stderr)
            return 2
    codes = check(texts)
    label = ",".join(argv)
    if codes:
        for code in codes:
            print(f"{label}: {code}")
        return 1
    print(f"{label}: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
