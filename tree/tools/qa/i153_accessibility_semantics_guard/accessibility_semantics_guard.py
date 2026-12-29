#!/usr/bin/env python3
"""Accessibility semantics label guard (I-153, Muse 19).

Statically checks accessibility labels without executing inspected content
and without any network access. Standard library only.

Inputs are .dart files (scanned textually) and/or .json manifests.
A manifest is a list of element records, or an object with an "elements"
list. Each record may carry: id, label, hint, role, interactive,
decorative.

Dart scanning notes (fixes R1-R5 after Muse 16's review):
- Only top-level named arguments of a widget block are read, so a nested
  child's label/tooltip/excludeSemantics is never attributed to its parent.
- Semantics hint/value are validated like label (empty, non-literal,
  dynamic, over-long, placeholder), but are not entered into the
  duplicate-label pool: a hint legitimately differs from, and may repeat
  wording of, labels elsewhere.
- Named constructors are covered: IconButton.* needs a tooltip;
  FloatingActionButton.* needs a tooltip, except .extended, which needs
  a label (a widget, so only its presence is checked) or a tooltip.
- Dart line/block comments are stripped before scanning (string literals
  are respected, block comments nest as in Dart), and widget names inside
  string literals are not treated as code.
- A directory that contributes no actually-scanned file is an error, not
  a silent clean result. Repeated paths are de-duplicated and file
  extensions are matched case-insensitively. In a directory scan, a .json
  file that parses but is not manifest-shaped (a list, or an object whose
  "elements" is a list) is skipped as a non-manifest config file; an
  unparseable .json still yields INVALID_JSON, and a .json file passed
  explicitly is always checked strictly as a manifest.

Exit codes: 0 = clean, 1 = issues found (including INVALID_JSON /
INVALID_MANIFEST in a scanned manifest), 2 = usage / IO error (missing or
unsupported file, or a directory with nothing scannable).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

MAX_LABEL_CHARS = 80
ALLOWED_ROLES = {
    "button", "link", "image", "header", "text", "textfield", "checkbox",
    "radio", "switch", "slider", "tab", "menu", "menuitem", "dialog",
    "list", "listitem", "progress", "toggle", "none",
}
PLACEHOLDER_RE = re.compile(
    r"\b(todo|fixme|xxx|lorem|placeholder|tbd)\b", re.IGNORECASE)
REDUNDANT_SUFFIX_RE = re.compile(
    r"\b(button|icon|image|picture|graphic)\s*$", re.IGNORECASE)
STRING_RE = re.compile(r"""(['"])((?:\\.|(?!\1).)*)\1""", re.DOTALL)
# Semantics only in its unnamed form; IconButton/FloatingActionButton also
# in named-constructor form (IconButton.filled, FloatingActionButton.small,
# .extended, ...). The trailing \( keeps IconButtonTheme( etc. out.
WIDGET_RE = re.compile(
    r"\b(Semantics|IconButton|FloatingActionButton)"
    r"(\.\w+)?\s*\(")


@dataclass
class Issue:
    code: str
    path: str
    line: int
    message: str


def normalize(label: str) -> str:
    return " ".join(label.split()).casefold()


def check_label(label, path, line, issues, seen, *, kind="label",
                register=True):
    """Validate one literal label; optionally register it for duplicates."""
    if not isinstance(label, str):
        issues.append(Issue("NON_STRING_LABEL", path, line,
                            f"{kind} is not a string: {label!r}"))
        return
    if not label.strip():
        issues.append(Issue("EMPTY_LABEL", path, line,
                            f"{kind} is empty or whitespace only"))
        return
    if len(label) > MAX_LABEL_CHARS:
        issues.append(Issue("LABEL_TOO_LONG", path, line,
                            f"{kind} is {len(label)} chars "
                            f"(max {MAX_LABEL_CHARS}): {label!r}"))
    if PLACEHOLDER_RE.search(label):
        issues.append(Issue("PLACEHOLDER_LABEL", path, line,
                            f"{kind} looks like a placeholder: {label!r}"))
    if REDUNDANT_SUFFIX_RE.search(label.strip()):
        issues.append(Issue("REDUNDANT_ROLE_WORD", path, line,
                            f"{kind} ends with a role word screen readers "
                            f"already announce: {label!r}"))
    if not register:
        return
    key = normalize(label)
    if key in seen:
        first_path, first_line = seen[key]
        issues.append(Issue("DUPLICATE_LABEL", path, line,
                            f"{kind} {label!r} duplicates the label at "
                            f"{first_path}:{first_line}"))
    else:
        seen[key] = (path, line)


def is_manifest_shape(data) -> bool:
    """True if parsed JSON looks like a manifest (list / {elements: list})."""
    if isinstance(data, list):
        return True
    return isinstance(data, dict) and isinstance(data.get("elements"), list)


def check_manifest(data, path, issues, seen):
    if isinstance(data, dict):
        elements = data.get("elements")
        if not isinstance(elements, list):
            issues.append(Issue("INVALID_MANIFEST", path, 0,
                                'object manifest needs an "elements" list'))
            return
    elif isinstance(data, list):
        elements = data
    else:
        issues.append(Issue("INVALID_MANIFEST", path, 0,
                            "manifest must be a list or an object with "
                            '"elements"'))
        return
    for index, element in enumerate(elements):
        where = f"element[{index}]"
        if not isinstance(element, dict):
            issues.append(Issue("INVALID_RECORD", path, 0,
                                f"{where} is not an object"))
            continue
        label = element.get("label")
        hint = element.get("hint")
        role = element.get("role")
        interactive = element.get("interactive") is True
        decorative = element.get("decorative") is True
        if role is not None and str(role).casefold() not in ALLOWED_ROLES:
            issues.append(Issue("UNKNOWN_ROLE", path, 0,
                                f"{where} has unknown role {role!r}"))
        if decorative and label:
            issues.append(Issue("DECORATIVE_WITH_LABEL", path, 0,
                                f"{where} is decorative but has label "
                                f"{label!r}; hide it from semantics instead"))
        if interactive and not (isinstance(label, str) and label.strip()):
            issues.append(Issue("MISSING_LABEL", path, 0,
                                f"{where} is interactive but has no label"))
        if label is not None:
            check_label(label, path, 0, issues, seen)
        if hint is not None:
            if isinstance(hint, str) and isinstance(label, str) and \
                    normalize(hint) == normalize(label) and hint.strip():
                issues.append(Issue("HINT_DUPLICATES_LABEL", path, 0,
                                    f"{where} hint repeats its label"))
            elif not (isinstance(hint, str) and hint.strip()):
                issues.append(Issue("EMPTY_HINT", path, 0,
                                    f"{where} hint is empty or not a string"))


# --- Dart text handling -------------------------------------------------
# A small scanner shared by comment stripping, string-span detection and
# bracket balancing. It understands Dart single/double-quoted strings,
# triple-quoted strings, raw strings (r'...'), escapes, and nested block
# comments. It does not parse interpolation interiors: a quote or comment
# marker inside ${...} is treated as part of the surrounding string.

def _string_end(text, i):
    """If a string literal starts at i, return the index just past it."""
    raw = text[i] == "r" and i + 1 < len(text) and text[i + 1] in "'\""
    j = i + 1 if raw else i
    if j >= len(text) or text[j] not in "'\"":
        return None
    quote = text[j]
    if text.startswith(quote * 3, j):
        end = text.find(quote * 3, j + 3)
        return len(text) if end == -1 else end + 3
    j += 1
    while j < len(text):
        ch = text[j]
        if ch == "\\" and not raw:
            j += 2
            continue
        if ch == quote:
            return j + 1
        if ch == "\n":  # unterminated single-line string; stop here
            return j
        j += 1
    return len(text)


def strip_comments(text):
    """Blank out // and /* */ comments, preserving length and newlines.

    String literals are respected: comment markers inside a string are
    kept, and quotes inside a comment do not start a string. Block
    comments nest, as in Dart.
    """
    out = list(text)
    i = 0
    while i < len(text):
        end = _string_end(text, i)
        if end is not None:
            i = end
            continue
        if text.startswith("//", i):
            j = text.find("\n", i)
            j = len(text) if j == -1 else j
            for k in range(i, j):
                out[k] = " "
            i = j
        elif text.startswith("/*", i):
            depth = 1
            j = i + 2
            while j < len(text) and depth:
                if text.startswith("/*", j):
                    depth += 1
                    j += 2
                elif text.startswith("*/", j):
                    depth -= 1
                    j += 2
                else:
                    j += 1
            for k in range(i, j):
                if out[k] != "\n":
                    out[k] = " "
            i = j
        else:
            i += 1
    return "".join(out)


def string_spans(text):
    """(start, end) spans of string literals in comment-free text."""
    spans = []
    i = 0
    while i < len(text):
        end = _string_end(text, i)
        if end is not None:
            spans.append((i, end))
            i = end
        else:
            i += 1
    return spans


def balanced_block(text, open_paren):
    """Return the text inside the parens starting at open_paren, or None."""
    depth = 0
    i = open_paren
    while i < len(text):
        end = _string_end(text, i)
        if end is not None:
            i = end
            continue
        ch = text[i]
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return text[open_paren + 1:i]
        i += 1
    return None


def top_level_args(block):
    """Map of top-level named argument name -> raw value text (R1).

    Only arguments at bracket depth 0 of the widget's own argument list
    are returned; anything inside a nested child widget, list, map or
    closure is invisible here, so it can neither supply nor silence the
    parent's arguments. Positional arguments are ignored.
    """
    args = {}
    depth = 0
    start = 0
    segments = []
    i = 0
    while i < len(block):
        end = _string_end(block, i)
        if end is not None:
            i = end
            continue
        ch = block[i]
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        elif ch == "," and depth == 0:
            segments.append(block[start:i])
            start = i + 1
        i += 1
    segments.append(block[start:])
    for segment in segments:
        match = re.match(r"\s*(\w+)\s*:(.*)\Z", segment, re.DOTALL)
        if match and match.group(1) not in args:
            args[match.group(1)] = match.group(2).strip()
    return args


def literal_value(value):
    """Literal text of a Dart string value, or None if not a literal.

    Handles raw strings and adjacent string literals ('حفظ ' 'الآن'),
    which Dart concatenates. Anything else (variable, call, ternary,
    concatenation with +) is not a plain literal.
    """
    parts = []
    rest = value.strip()
    while rest:
        raw = rest.startswith(("r'", 'r"'))
        body = rest[1:] if raw else rest
        if body.startswith(("'''", '"""')):
            quote = body[:3]
            end = body.find(quote, 3)
            if end == -1:
                return None
            parts.append(body[3:end])
            rest = body[end + 3:].strip()
            continue
        match = STRING_RE.match(body)
        if not match:
            return None
        parts.append(match.group(2))
        rest = body[match.end():].strip()
    return "".join(parts) if parts else None


def literal_arg(args, name):
    """(found, literal_or_None) for a top-level named argument."""
    if name not in args:
        return False, None
    return True, literal_value(args[name])


def bool_arg_true(args, name):
    """True only if the top-level argument is exactly the literal true."""
    return args.get(name, "").strip() == "true"


def line_of(text, offset):
    return text.count("\n", 0, offset) + 1


def check_spoken_text(widget, arg, args, path, line, issues, seen,
                      register=True):
    """Validate one spoken-text argument; return True if it was present."""
    found, literal = literal_arg(args, arg)
    if not found:
        return False
    if literal is None:
        issues.append(Issue(
            "NON_LITERAL_LABEL", path, line,
            f"{widget} {arg} is not a string literal and "
            "cannot be verified statically"))
        return True
    if "$" in literal:
        issues.append(Issue(
            "DYNAMIC_LABEL", path, line,
            f"{widget} {arg} uses interpolation and cannot "
            f"be fully verified: {literal!r}"))
        literal = re.sub(r"\$\{[^}]*\}|\$\w+", " ", literal)
        if not literal.strip():
            return True
    check_label(literal, path, line, issues, seen,
                kind=f"{widget} {arg}", register=register)
    return True


def check_dart(text, path, issues, seen):
    text = strip_comments(text)
    spans = string_spans(text)

    def in_string(pos):
        return any(start <= pos < end for start, end in spans)

    for match in WIDGET_RE.finditer(text):
        if in_string(match.start()):
            continue
        widget, constructor = match.group(1), match.group(2) or ""
        if widget == "Semantics" and constructor:
            continue  # e.g. Semantics.fromProperties: not scanned
        line = line_of(text, match.start())
        block = balanced_block(text, match.end() - 1)
        if block is None:
            issues.append(Issue("UNBALANCED_WIDGET", path, line,
                                f"{widget}{constructor}(...) is not "
                                "balanced"))
            continue
        args = top_level_args(block)
        if widget == "Semantics":
            if bool_arg_true(args, "excludeSemantics") or \
                    bool_arg_true(args, "hidden"):
                continue
            has_label = check_spoken_text(
                widget, "label", args, path, line, issues, seen)
            # R2: hint/value are checked like label when present, and
            # their (valid) presence can stand in for a label.
            has_hint = check_spoken_text(
                widget, "hint", args, path, line, issues, seen,
                register=False)
            has_value = check_spoken_text(
                widget, "value", args, path, line, issues, seen,
                register=False)
            if not (has_label or has_hint or has_value
                    or bool_arg_true(args, "explicitChildNodes")):
                issues.append(Issue(
                    "MISSING_SEMANTICS_LABEL", path, line,
                    "Semantics(...) has no label, hint, value or "
                    "explicitChildNodes: true"))
        elif widget == "FloatingActionButton" and \
                constructor == ".extended":
            # R3: .extended carries a visible label widget; a tooltip
            # also satisfies it. The label widget itself is not a string
            # literal, so only its presence is checked.
            has_tooltip = check_spoken_text(
                widget, "tooltip", args, path, line, issues, seen)
            if not has_tooltip and "label" not in args:
                issues.append(Issue(
                    "MISSING_TOOLTIP", path, line,
                    "FloatingActionButton.extended(...) has no label or "
                    "tooltip; icon-only controls need a spoken label"))
        else:
            # IconButton, IconButton.*, FloatingActionButton and its
            # other named constructors (.small/.large/...).
            if not check_spoken_text(widget, "tooltip", args, path, line,
                                     issues, seen):
                issues.append(Issue(
                    "MISSING_TOOLTIP", path, line,
                    f"{widget}{constructor}(...) has no tooltip; "
                    "icon-only controls need a spoken label"))


def collect(paths):
    """Resolve CLI paths to de-duplicated files to scan (R5).

    Returns (entries, directories) where entries maps a resolved path to
    {"path": Path, "explicit": bool, "dirs": set of directory indexes}
    in first-seen order, and directories is the list of explicitly
    passed directory paths (as given). A file reached both explicitly
    and via a directory is scanned once, with explicit strictness.
    """
    entries = {}
    directories = []

    def add(file, explicit, dir_index=None):
        key = file.resolve()
        entry = entries.setdefault(
            key, {"path": file, "explicit": False, "dirs": set()})
        entry["explicit"] = entry["explicit"] or explicit
        if dir_index is not None:
            entry["dirs"].add(dir_index)

    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            dir_index = len(directories)
            directories.append(raw)
            for file in sorted(p.rglob("*")):
                if file.is_file() and \
                        file.suffix.lower() in (".dart", ".json"):
                    add(file, explicit=False, dir_index=dir_index)
        else:
            add(p, explicit=True)
    return entries, directories


def run(paths):
    entries, directories = collect(paths)
    issues, seen = [], {}
    scanned_dirs = set()
    for entry in entries.values():
        file = entry["path"]
        path = str(file)
        suffix = file.suffix.lower()
        if suffix not in (".dart", ".json"):
            return None, f"unsupported file type: {path} (use .dart/.json)"
        try:
            text = file.read_text(encoding="utf-8")
        except OSError as exc:
            return None, f"cannot read {path}: {exc}"
        if suffix == ".json":
            try:
                data = json.loads(text)
            except json.JSONDecodeError as exc:
                issues.append(Issue("INVALID_JSON", path, exc.lineno,
                                    f"invalid JSON: {exc.msg}"))
                scanned_dirs |= entry["dirs"]
                continue
            if not entry["explicit"] and not is_manifest_shape(data):
                # Directory scan: a parseable non-manifest .json is a
                # config file, not a broken manifest. It does not count
                # as scanned for its directory (see below).
                continue
            check_manifest(data, path, issues, seen)
        else:
            check_dart(text, path, issues, seen)
        scanned_dirs |= entry["dirs"]
    # R5: a directory that contributed no actually-scanned file (empty,
    # no .dart/.json, or only non-manifest .json) is an error, never a
    # silent clean result.
    for index, raw in enumerate(directories):
        if index not in scanned_dirs:
            return None, (f"no scannable .dart/.json files under "
                          f"directory: {raw}")
    if not entries:
        return None, "no files to scan"
    return issues, None


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Check accessibility semantics labels in Dart sources "
                    "and JSON manifests (static only, no execution).")
    parser.add_argument("paths", nargs="+",
                        help=".dart/.json files or directories to scan")
    parser.add_argument("--json", action="store_true",
                        help="print issues as JSON")
    args = parser.parse_args(argv)
    issues, error = run(args.paths)
    if error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps([asdict(i) for i in issues],
                         ensure_ascii=False, indent=2))
    else:
        for issue in issues:
            print(f"{issue.path}:{issue.line}: {issue.code}: "
                  f"{issue.message}")
        print(f"{len(issues)} issue(s)")
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
