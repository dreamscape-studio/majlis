#!/usr/bin/env python3
"""Safe text output guard (I-192).

Rejects line-injection, ANSI escape and control/format characters in text
that other guards/tools intend to print, failing closed.

The guard never prints a raw offending character, a raw input line, or a raw
input name: names are sanitised (any control, format/bidi, line-separator or
otherwise non-printable character is shown as a \\uXXXX escape) in both text
and JSON output, and JSON is emitted with ensure_ascii=True.

Exit codes: 0 = clean, 1 = issues found, 2 = usage/input/read error,
invalid UTF-8, or size-limit overflow. Standard library only, no network,
and inspected content is never executed.
"""

import json
import os
import stat
import sys
import unicodedata

MAX_BYTES = 10 * 1024 * 1024  # 10 MiB per input

# Format / bidi-control characters that are always issues.
FORMAT_BIDI = frozenset(
    [0x00AD, 0x061C, 0x180E, 0x200B, 0x200E, 0x200F, 0xFEFF]
    + list(range(0x202A, 0x202F))   # U+202A..U+202E
    + list(range(0x2060, 0x2065))   # U+2060..U+2064
    + list(range(0x2066, 0x206A))   # U+2066..U+2069
)
# Explicitly allowed joiners (Arabic/Persian text, emoji sequences):
# U+200C ZERO WIDTH NON-JOINER and U+200D ZERO WIDTH JOINER are NOT issues.
ALLOWED_JOINERS = frozenset([0x200C, 0x200D])

LINE_INJECTION = frozenset([0x000D, 0x0085, 0x2028, 0x2029])  # CR, NEL, LS, PS

USAGE = (
    "usage: safe_text_output_guard.py [--format text|json] [--allow-tab] "
    "[--single-line] [FILE ...]"
)


def sanitize_name(name):
    """Return a display-safe version of an input name.

    Any character that is a control, format/bidi, line/paragraph separator,
    surrogate, unassigned/private-use category-C character, DEL, or a
    backslash is replaced by a literal \\uXXXX (or \\UXXXXXXXX) escape, so
    the guard's own output can never carry a raw control/ANSI/CR character
    smuggled in through a file name.
    """
    out = []
    for ch in name:
        cp = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif (
            cp < 0x20
            or cp == 0x7F
            or 0x80 <= cp <= 0x9F
            or cp in FORMAT_BIDI
            or cp in LINE_INJECTION
            or unicodedata.category(ch).startswith("C")
        ):
            if cp <= 0xFFFF:
                out.append("\\u%04x" % cp)
            else:
                out.append("\\U%08x" % cp)
        else:
            out.append(ch)
    return "".join(out)


def _category(cp, allow_tab):
    """Issue category for a code point, or None if the character is allowed
    (ignoring the --single-line LF rule, handled by the scanner)."""
    if cp == 0x1B:
        return "ansi-escape"
    if cp in LINE_INJECTION:
        return "line-injection"
    if cp == 0x09:  # TAB
        return None if allow_tab else "control"
    if cp == 0x0A:  # LF
        return None
    if cp < 0x20 or cp == 0x7F or 0x80 <= cp <= 0x9F:
        return "control"
    if cp in FORMAT_BIDI:
        return "format/bidi"
    return None


def scan_text(text, allow_tab=False, single_line=False):
    """Return a list of issues for decoded text.

    Each issue is a dict with 1-based line/column (lines split on LF only),
    the code point as "U+XXXX" (or None for EMPTY_INPUT), and a category.
    The raw character is never included.
    """
    issues = []
    if text == "":
        issues.append(
            {"line": 1, "column": 1, "codepoint": None,
             "code": "EMPTY_INPUT", "category": "empty-input"}
        )
        return issues
    line = 1
    column = 1
    last_index = len(text) - 1
    for index, ch in enumerate(text):
        cp = ord(ch)
        if cp == 0x0A:
            # LF: allowed normally; with --single-line only one final LF.
            if single_line and index != last_index:
                issues.append(
                    {"line": line, "column": column, "codepoint": "U+000A",
                     "code": "U+000A", "category": "line-injection"}
                )
            line += 1
            column = 1
            continue
        category = _category(cp, allow_tab)
        if category is not None:
            code = "U+%04X" % cp
            issues.append(
                {"line": line, "column": column, "codepoint": code,
                 "code": code, "category": category}
            )
        column += 1
    return issues


class InputError(Exception):
    """Usage/input/read error; message is already display-safe."""


def _read_limited(stream, max_bytes, display_name):
    data = stream.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise InputError(
            "%s: input exceeds size limit of %d bytes" % (display_name, max_bytes)
        )
    return data


def _read_file(path, max_bytes):
    display = sanitize_name(path)
    try:
        st = os.lstat(path)
    except OSError:
        raise InputError("%s: cannot stat input" % display)
    if stat.S_ISLNK(st.st_mode):
        raise InputError("%s: symbolic link inputs are not allowed" % display)
    if not stat.S_ISREG(st.st_mode):
        raise InputError("%s: not a regular file" % display)
    if st.st_size > max_bytes:
        raise InputError(
            "%s: input exceeds size limit of %d bytes" % (display, max_bytes)
        )
    try:
        with open(path, "rb") as handle:
            fst = os.fstat(handle.fileno())
            if not stat.S_ISREG(fst.st_mode):
                raise InputError("%s: not a regular file" % display)
            return _read_limited(handle, max_bytes, display)
    except InputError:
        raise
    except OSError:
        raise InputError("%s: cannot read input" % display)


def _decode(data, display_name):
    try:
        return data.decode("utf-8", "strict")
    except UnicodeDecodeError as exc:
        raise InputError(
            "%s: invalid UTF-8 at byte offset %d" % (display_name, exc.start)
        )


def _parse_args(argv):
    """Return (fmt, allow_tab, single_line, files) or raise InputError."""
    fmt = "text"
    allow_tab = False
    single_line = False
    files = []
    i = 0
    end_of_options = False
    while i < len(argv):
        arg = argv[i]
        if end_of_options or arg == "-" or not arg.startswith("-") or arg == "":
            files.append(arg)
        elif arg == "--":
            end_of_options = True
        elif arg == "--allow-tab":
            allow_tab = True
        elif arg == "--single-line":
            single_line = True
        elif arg == "--format":
            i += 1
            if i >= len(argv) or argv[i] not in ("text", "json"):
                raise InputError("--format requires a value: text or json")
            fmt = argv[i]
        elif arg.startswith("--format="):
            value = arg[len("--format="):]
            if value not in ("text", "json"):
                raise InputError("--format requires a value: text or json")
            fmt = value
        elif arg in ("-h", "--help"):
            raise _HelpRequested()
        else:
            raise InputError("unknown option: %s" % sanitize_name(arg))
        i += 1
    return fmt, allow_tab, single_line, files


class _HelpRequested(Exception):
    pass


def _emit_error(message, fmt, stderr):
    if fmt == "json":
        payload = {"status": "error", "errors": [message]}
        stderr.write(json.dumps(payload, ensure_ascii=True) + "\n")
    else:
        stderr.write("error: %s\n" % message)


def main(argv=None, stdin_buffer=None, stdout=None, stderr=None,
         max_bytes=MAX_BYTES):
    if argv is None:
        argv = sys.argv[1:]
    if stdout is None:
        stdout = sys.stdout
    if stderr is None:
        stderr = sys.stderr

    try:
        fmt, allow_tab, single_line, files = _parse_args(argv)
    except _HelpRequested:
        stdout.write(USAGE + "\n")
        return 0
    except InputError as exc:
        _emit_error(str(exc), "text", stderr)
        stderr.write(USAGE + "\n")
        return 2

    # Resolve the input list: no files means stdin; "-" means stdin once.
    if not files:
        files = ["-"]
    if files.count("-") > 1:
        _emit_error("stdin ('-') may be given at most once", fmt, stderr)
        return 2
    seen_resolved = set()
    for path in files:
        if path == "-":
            continue
        resolved = os.path.realpath(path)
        if resolved in seen_resolved:
            _emit_error(
                "%s: duplicate input path" % sanitize_name(path), fmt, stderr
            )
            return 2
        seen_resolved.add(resolved)

    # Read and decode everything first: any input error fails closed with
    # exit 2 and no partial report on stdout.
    inputs = []  # (display_name, text)
    try:
        for path in files:
            if path == "-":
                display = "<stdin>"
                stream = stdin_buffer if stdin_buffer is not None else sys.stdin.buffer
                data = _read_limited(stream, max_bytes, display)
            else:
                display = sanitize_name(path)
                data = _read_file(path, max_bytes)
            inputs.append((display, _decode(data, display)))
    except InputError as exc:
        _emit_error(str(exc), fmt, stderr)
        return 2

    all_issues = []
    clean_inputs = 0
    for display, text in inputs:
        found = scan_text(text, allow_tab=allow_tab, single_line=single_line)
        if not found:
            clean_inputs += 1
        for issue in found:
            entry = {"input": display}
            entry.update(issue)
            all_issues.append(entry)

    status = "clean" if not all_issues else "issues"
    if fmt == "json":
        payload = {
            "status": status,
            "inputs": [display for display, _ in inputs],
            "issues": all_issues,
            "summary": {
                "inputs": len(inputs),
                "issues": len(all_issues),
                "clean_inputs": clean_inputs,
            },
        }
        stdout.write(json.dumps(payload, ensure_ascii=True) + "\n")
    else:
        for issue in all_issues:
            stdout.write(
                "ISSUE %s:%d:%d %s %s\n"
                % (issue["input"], issue["line"], issue["column"],
                   issue["code"], issue["category"])
            )
        stdout.write(
            "SUMMARY status=%s inputs=%d issues=%d clean_inputs=%d\n"
            % (status, len(inputs), len(all_issues), clean_inputs)
        )
    return 0 if not all_issues else 1


if __name__ == "__main__":
    for _stream in (sys.stdout, sys.stderr):
        try:
            _stream.reconfigure(encoding="utf-8", errors="backslashreplace")
        except Exception:
            pass
    sys.exit(main())
