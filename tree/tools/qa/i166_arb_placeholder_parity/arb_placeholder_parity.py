#!/usr/bin/env python3
"""Fail-closed ARB placeholder-parity guard for Majlis (I-166).

Compares one reference ARB file against one or more locale ARB files and
fails closed on: missing keys, extra keys, duplicate JSON keys (at any
object level), placeholder-set differences per key, non-string message
values, malformed metadata types, and ICU placeholder syntax errors.

Exit codes:
  0  clean parity
  1  parity / content issues found
  2  usage or input error (missing/unreadable file, invalid JSON,
     NaN/Infinity, zero comparison files, empty reference, ...)

Output names keys and placeholders only; message values are never printed.

Placeholder syntax (ICU MessageFormat subset, as used by Flutter gen_l10n):
  {name}                                  simple placeholder
  {name, number} / {name, date, style}    typed placeholder
  {count, plural, =0 {...} other {...}}  plural (selectordinal likewise)
  {gender, select, female {...} other {...}}
Branches may nest further placeholders; branch selector words (one/other/
female/...) are never reported as placeholders. ``other`` is required for
plural/select/selectordinal, duplicate selectors are rejected, and plural
selectors must be zero/one/two/few/many/other or =<number>.

Apostrophe quoting follows ICU: ``''`` is a literal apostrophe, and a
single ``'`` before one of ``{}#`` starts a quoted literal ending at the
next single ``'`` (so ``'{'`` and ``'{}'`` are literal braces, not a
placeholder). A lone apostrophe before any other character is literal
text (e.g. French ``l'utilisateur``). Deliberate fail-closed choices:
an unterminated quoted literal is an error, a bare ``{}`` is an error
(empty placeholder name), and unbalanced braces are errors.

Metadata: ``@key`` entries and ``@@locale`` (and other ``@@`` globals)
are excluded from key/placeholder parity, but their types are checked
when present: ``@@locale`` must be a string; ``@key`` must be an object
for an existing message key, its ``description``/``type`` must be
strings, and its ``placeholders`` object, when present, must declare
exactly the placeholders extracted from that message.

Depth limits (fail closed, never a traceback): ICU argument nesting
deeper than 100 levels is a ``placeholder-syntax`` issue with
``error=nesting-too-deep`` (exit 1); JSON nesting deeper than 100
levels is an input error ``json-nesting-too-deep`` (exit 2). A leading
UTF-8 BOM is accepted (decoded as utf-8-sig). Passing the same file
twice is an input error (exit 2), detected by resolved path and by
``(st_dev, st_ino)`` identity, so hardlinks and symlinks count too.
Numeric plural/selectordinal selectors are compared by numeric value
for duplicate detection, so ``=1``, ``=1.0`` and ``=01`` collide.
In text output, file names, keys and declared placeholder names that
are not safe to print (whitespace, quotes, control/format/line-separator
characters such as newline or ESC) are shown as a quoted, escaped
representation, so they cannot forge extra ``OK``/``FAIL`` lines or
inject terminal escapes; JSON output is escaped by the JSON encoder.
Message values are never printed in either format.

Standard library only. No network, no writes.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

NAME_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
KEY_RE = re.compile(r"[A-Za-z][A-Za-z0-9_]*")
TYPE_RE = re.compile(r"[a-z]+")
SELECTOR_RE = re.compile(r"=[0-9]+(?:\.[0-9]+)?|[A-Za-z][A-Za-z0-9_]*")
OFFSET_RE = re.compile(r"offset\s*:\s*[0-9]+")
KNOWN_TYPES = {
    "number", "date", "time", "plural", "select", "selectordinal",
    "spellout", "ordinal", "duration",
}
BRANCH_TYPES = {"plural", "select", "selectordinal"}
PLURAL_SELECTORS = {"zero", "one", "two", "few", "many", "other"}
MAX_ICU_DEPTH = 100
MAX_JSON_DEPTH = 100


def safe_text(value: str) -> str:
    """Return *value* unchanged if safe to print on one text line.

    Unsafe values (empty, or containing whitespace, a double quote, or
    control/format/line-separator characters such as newline or ESC)
    are returned as a double-quoted representation with those characters
    escaped (``\\n``, ``\\u001b``, ...), so a crafted key or file name
    cannot forge extra output lines or inject terminal escapes.
    """
    def unsafe(ch: str) -> bool:
        # Must be escaped even inside the quoted representation.
        return (ch != " " and ch.isspace()) or ch == '"' or \
            unicodedata.category(ch) in ("Cc", "Cf", "Zl", "Zp", "Cs")

    # A plain space only forces quoting (it stays literal inside the
    # quotes, where it cannot forge a line or a field boundary).
    if value and " " not in value and not any(unsafe(ch) for ch in value):
        return value
    out = ['"']
    for ch in value:
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif unsafe(ch):
            code = ord(ch)
            out.append(f"\\u{code:04x}" if code <= 0xFFFF
                       else f"\\U{code:08x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


class PlaceholderError(ValueError):
    """ICU placeholder syntax error; str() is a stable kind, never text."""

    def __init__(self, kind: str, pos: int):
        super().__init__(kind)
        self.kind = kind
        self.pos = pos


class _Parser:
    def __init__(self, text: str):
        self.text = text
        self.i = 0
        self.names: set[str] = set()
        self.depth = 0

    def error(self, kind: str, pos: int | None = None):
        raise PlaceholderError(kind, self.i if pos is None else pos)

    def parse(self) -> set[str]:
        self._message(stop_at_brace=False)
        return self.names

    def _message(self, stop_at_brace: bool) -> None:
        text, n = self.text, len(self.text)
        while self.i < n:
            ch = text[self.i]
            if ch == "'":
                self._apostrophe()
            elif ch == "{":
                self._argument()
            elif ch == "}":
                if stop_at_brace:
                    return
                self.error("unbalanced-close-brace")
            else:
                self.i += 1
        if stop_at_brace:
            self.error("unbalanced-open-brace")

    def _apostrophe(self) -> None:
        text, n = self.text, len(self.text)
        nxt = text[self.i + 1] if self.i + 1 < n else ""
        if nxt == "'":  # '' -> literal apostrophe
            self.i += 2
            return
        if nxt and nxt in "{}#":  # quoted literal until next single '
            start = self.i
            self.i += 1
            while self.i < n:
                if text[self.i] == "'":
                    if self.i + 1 < n and text[self.i + 1] == "'":
                        self.i += 2
                        continue
                    self.i += 1
                    return
                self.i += 1
            self.error("unterminated-quoted-literal", start)
        self.i += 1  # lone apostrophe before other chars is literal

    def _skip_ws(self) -> None:
        while self.i < len(self.text) and self.text[self.i] in " \t\n\r":
            self.i += 1

    def _expect(self, ch: str, kind: str) -> None:
        if self.i >= len(self.text):
            self.error("unbalanced-open-brace")
        if self.text[self.i] != ch:
            self.error(kind)
        self.i += 1

    def _argument(self) -> None:
        start = self.i
        self.depth += 1
        if self.depth > MAX_ICU_DEPTH:
            self.error("nesting-too-deep", start)
        try:
            self._argument_body(start)
        finally:
            self.depth -= 1

    def _argument_body(self, start: int) -> None:
        self.i += 1  # consume {
        self._skip_ws()
        m = NAME_RE.match(self.text, self.i)
        if not m:
            self.error("invalid-placeholder-name", start)
        self.names.add(m.group(0))
        self.i = m.end()
        self._skip_ws()
        if self.i < len(self.text) and self.text[self.i] == "}":
            self.i += 1
            return
        self._expect(",", "expected-comma-or-close-brace")
        self._skip_ws()
        m = TYPE_RE.match(self.text, self.i)
        if not m or m.group(0) not in KNOWN_TYPES:
            self.error("unknown-placeholder-type")
        fmt = m.group(0)
        self.i = m.end()
        self._skip_ws()
        if self.i < len(self.text) and self.text[self.i] == "}":
            if fmt in BRANCH_TYPES:
                self.error("missing-branches", start)
            self.i += 1
            return
        self._expect(",", "expected-comma-or-close-brace")
        if fmt in BRANCH_TYPES:
            self._branches(fmt, start)
        else:
            self._style(start)

    def _style(self, start: int) -> None:
        """Typed style (e.g. date pattern) up to the closing brace."""
        text, n = self.text, len(self.text)
        begin = self.i
        while self.i < n:
            ch = text[self.i]
            if ch == "'":
                self._apostrophe()
            elif ch == "{":
                self.error("unexpected-open-brace-in-style")
            elif ch == "}":
                if not text[begin:self.i].strip():
                    self.error("empty-style", start)
                self.i += 1
                return
            else:
                self.i += 1
        self.error("unbalanced-open-brace", start)

    def _branches(self, fmt: str, start: int) -> None:
        self._skip_ws()
        if fmt in ("plural", "selectordinal"):
            m = OFFSET_RE.match(self.text, self.i)
            if m:
                self.i = m.end()
        selectors: set[str] = set()
        while True:
            self._skip_ws()
            if self.i >= len(self.text):
                self.error("unbalanced-open-brace", start)
            if self.text[self.i] == "}":
                self.i += 1
                break
            m = SELECTOR_RE.match(self.text, self.i)
            if not m:
                self.error("invalid-branch-selector")
            selector = m.group(0)
            self.i = m.end()
            if fmt in ("plural", "selectordinal") and not selector.startswith("=") \
                    and selector not in PLURAL_SELECTORS:
                self.error("invalid-plural-selector")
            # Numeric selectors collide by value: =1, =1.0 and =01 are
            # the same selector (Decimal is exact for these literals).
            canonical = selector
            if selector.startswith("="):
                canonical = "=" + format(
                    Decimal(selector[1:]).normalize(), "f")
            if canonical in selectors:
                self.error("duplicate-branch-selector")
            selectors.add(canonical)
            self._skip_ws()
            self._expect("{", "expected-branch-open-brace")
            self._message(stop_at_brace=True)
            self._expect("}", "unbalanced-open-brace")
        if not selectors:
            self.error("missing-branches", start)
        if "other" not in selectors:
            self.error("missing-other-branch", start)


def extract_placeholders(text: str) -> set[str]:
    """Return placeholder variable names in an ICU message string.

    Raises PlaceholderError (kind + position only) on malformed syntax,
    including nesting deeper than MAX_ICU_DEPTH.
    """
    try:
        return _Parser(text).parse()
    except RecursionError:  # belt and braces; depth limit fires first
        raise PlaceholderError("nesting-too-deep", 0) from None


@dataclass
class Issue:
    file: str
    kind: str
    key: str | None = None
    detail: str = ""

    def line(self) -> str:
        parts = [f"ISSUE {safe_text(self.file)}: {self.kind}"]
        if self.key is not None:
            parts.append(f"key={safe_text(self.key)}")
        if self.detail:
            parts.append(self.detail)
        return " ".join(parts)

    def as_dict(self) -> dict:
        return {"file": self.file, "kind": self.kind,
                "key": self.key, "detail": self.detail}


@dataclass
class ArbFile:
    path: str
    messages: dict[str, set[str] | None] = field(default_factory=dict)
    issues: list[Issue] = field(default_factory=list)
    input_error: str | None = None


def _reject_constant(name: str):
    raise ValueError(f"non-json-constant:{name}")


def _json_nesting_too_deep(text: str) -> bool:
    """True if {/[ nesting (outside strings) exceeds MAX_JSON_DEPTH."""
    depth = 0
    in_string = False
    escaped = False
    for ch in text:
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
        elif ch == '"':
            in_string = True
        elif ch in "{[":
            depth += 1
            if depth > MAX_JSON_DEPTH:
                return True
        elif ch in "}]":
            depth = max(0, depth - 1)
    return False


def load_arb(path: str) -> ArbFile:
    result = ArbFile(path=path)
    try:
        raw = Path(path).read_bytes()
    except OSError as exc:
        result.input_error = f"unreadable-file errno={exc.errno}"
        return result
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        result.input_error = f"invalid-utf8 position={exc.start}"
        return result

    duplicates: list[str] = []

    def pairs_hook(pairs):
        obj = {}
        for k, v in pairs:
            if k in obj:
                duplicates.append(k)
            else:
                obj[k] = v
        return obj

    if _json_nesting_too_deep(text):
        result.input_error = f"json-nesting-too-deep limit={MAX_JSON_DEPTH}"
        return result
    try:
        data = json.loads(text, object_pairs_hook=pairs_hook,
                          parse_constant=_reject_constant)
    except RecursionError:  # belt and braces; depth scan fires first
        result.input_error = f"json-nesting-too-deep limit={MAX_JSON_DEPTH}"
        return result
    except json.JSONDecodeError as exc:
        result.input_error = (f"invalid-json line={exc.lineno} "
                              f"column={exc.colno}")
        return result
    except ValueError as exc:  # NaN / Infinity / -Infinity via parse_constant
        result.input_error = str(exc)
        return result

    if not isinstance(data, dict):
        result.input_error = "top-level-not-object"
        return result

    for dup in sorted(set(duplicates)):
        result.issues.append(Issue(path, "duplicate-key", dup))

    metadata: dict[str, object] = {}
    for key, value in data.items():
        if key.startswith("@@"):
            if key == "@@locale" and not isinstance(value, str):
                result.issues.append(Issue(
                    path, "metadata-type", key,
                    f"expected=string got={type(value).__name__}"))
            continue
        if key.startswith("@"):
            metadata[key[1:]] = value
            continue
        if not KEY_RE.fullmatch(key):
            result.issues.append(Issue(path, "invalid-key", key))
        if not isinstance(value, str):
            result.issues.append(Issue(
                path, "non-string-value", key,
                f"got={type(value).__name__}"))
            result.messages[key] = None
            continue
        try:
            result.messages[key] = extract_placeholders(value)
        except PlaceholderError as exc:
            result.issues.append(Issue(
                path, "placeholder-syntax", key,
                f"error={exc.kind} position={exc.pos}"))
            result.messages[key] = None

    for key, value in sorted(metadata.items()):
        _check_metadata(result, key, value)
    return result


def _check_metadata(result: ArbFile, key: str, value: object) -> None:
    path = result.path
    if key not in result.messages:
        result.issues.append(Issue(path, "orphan-metadata", "@" + key))
    if not isinstance(value, dict):
        result.issues.append(Issue(
            path, "metadata-type", "@" + key,
            f"expected=object got={type(value).__name__}"))
        return
    for field_name in ("description", "type"):
        if field_name in value and not isinstance(value[field_name], str):
            result.issues.append(Issue(
                path, "metadata-type", "@" + key,
                f"field={field_name} expected=string "
                f"got={type(value[field_name]).__name__}"))
    if "placeholders" not in value:
        return
    declared = value["placeholders"]
    if not isinstance(declared, dict):
        result.issues.append(Issue(
            path, "metadata-type", "@" + key,
            f"field=placeholders expected=object "
            f"got={type(declared).__name__}"))
        return
    for name, spec in sorted(declared.items()):
        if not NAME_RE.fullmatch(name):
            result.issues.append(Issue(
                path, "metadata-placeholder-name", "@" + key,
                f"placeholder={safe_text(name)}"))
        if not isinstance(spec, dict):
            result.issues.append(Issue(
                path, "metadata-type", "@" + key,
                f"placeholder={safe_text(name)} expected=object "
                f"got={type(spec).__name__}"))
            continue
        for field_name in ("type", "format"):
            if field_name in spec and not isinstance(spec[field_name], str):
                result.issues.append(Issue(
                    path, "metadata-type", "@" + key,
                    f"placeholder={safe_text(name)} field={field_name} "
                    f"expected=string got={type(spec[field_name]).__name__}"))
    actual = result.messages.get(key)
    if actual is not None and set(declared) != actual:
        missing = ",".join(safe_text(n) for n in sorted(actual - set(declared))) or "-"
        extra = ",".join(safe_text(n) for n in sorted(set(declared) - actual)) or "-"
        result.issues.append(Issue(
            path, "metadata-placeholder-mismatch", "@" + key,
            f"undeclared=[{missing}] unused=[{extra}]"))


def compare(reference: ArbFile, other: ArbFile) -> list[Issue]:
    issues: list[Issue] = []
    ref_keys, other_keys = set(reference.messages), set(other.messages)
    for key in sorted(ref_keys - other_keys):
        issues.append(Issue(other.path, "missing-key", key))
    for key in sorted(other_keys - ref_keys):
        issues.append(Issue(other.path, "extra-key", key))
    for key in sorted(ref_keys & other_keys):
        ref_ph, other_ph = reference.messages[key], other.messages[key]
        if ref_ph is None or other_ph is None:
            continue  # syntax/type issue already reported for that key
        if ref_ph != other_ph:
            missing = ",".join(safe_text(n) for n in sorted(ref_ph - other_ph)) or "-"
            extra = ",".join(safe_text(n) for n in sorted(other_ph - ref_ph)) or "-"
            issues.append(Issue(
                other.path, "placeholder-mismatch", key,
                f"missing=[{missing}] extra=[{extra}]"))
    return issues


def run(reference_path: str, comparison_paths: list[str]) -> tuple[int, list[str], list[Issue]]:
    """Return (exit_code, input_error_lines, issues)."""
    input_errors: list[str] = []
    paths = [reference_path, *comparison_paths]
    resolved = [str(Path(p).resolve()) for p in paths]
    identities = []
    for p in paths:
        try:
            st = os.stat(p)  # follows symlinks
        except OSError:
            continue  # load_arb reports the unreadable file below
        identities.append((st.st_dev, st.st_ino))
    if len(set(resolved)) != len(resolved) \
            or len(set(identities)) != len(identities):
        # Same file twice, by resolved path or by identity (hardlink).
        input_errors.append("INPUT-ERROR duplicate-file-argument")
    files = [load_arb(p) for p in paths]
    for f in files:
        if f.input_error:
            input_errors.append(f"INPUT-ERROR {safe_text(f.path)}: {f.input_error}")
    reference, others = files[0], files[1:]
    if not reference.input_error and not reference.messages:
        input_errors.append(
            f"INPUT-ERROR {safe_text(reference.path)}: empty-reference-no-message-keys")
    issues: list[Issue] = []
    for f in files:
        issues.extend(f.issues)
    if not reference.input_error:
        for other in others:
            if not other.input_error:
                issues.extend(compare(reference, other))
    issues.sort(key=lambda i: (i.file, i.kind, i.key or "", i.detail))
    if input_errors:
        return 2, sorted(set(input_errors)), issues
    return (1 if issues else 0), [], issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="arb_placeholder_parity.py",
        description="Fail-closed ARB key/placeholder parity guard (I-166).")
    parser.add_argument("--reference", required=True,
                        help="reference ARB file (e.g. app_ar.arb)")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("comparisons", nargs="*",
                        help="one or more locale ARB files to compare")
    args = parser.parse_args(argv)
    if not args.comparisons:
        parser.error("at least one comparison ARB file is required")
    try:
        code, input_errors, issues = run(args.reference, args.comparisons)
    except RecursionError:  # last-resort guard; depth limits fire first
        code, input_errors, issues = 2, ["INPUT-ERROR nesting-too-deep"], []
    if args.format == "json":
        print(json.dumps({
            "exit_code": code,
            "input_errors": input_errors,
            "issues": [i.as_dict() for i in issues],
        }, ensure_ascii=False, sort_keys=True))
    else:
        for line in input_errors:
            print(line)
        for issue in issues:
            print(issue.line())
        if code == 0:
            print(f"OK reference={safe_text(args.reference)} "
                  f"compared={len(args.comparisons)} issues=0")
        else:
            print(f"FAIL exit={code} input_errors={len(input_errors)} "
                  f"issues={len(issues)}")
    return code


if __name__ == "__main__":
    sys.exit(main())
