#!/usr/bin/env python3
"""I-520 manifest size parity guard.

Compares byte sizes declared in a delivery report with the actual
sizes of the named files. Read-only, standard library only.

Exit 0: every visible declaration matches an existing regular file.
Exit 1: JSON findings (mismatch, missing, conflict, escape, none).
Exit 2: input unreadable / no input / bad --base (INPUT_UNREADABLE).
"""
import argparse
import json
import os
import re
import sys

PREFIX = "MANIFEST_SIZE_PARITY_GUARD_"

# Arabic-Indic and Extended Arabic-Indic digits -> ASCII.
_DIGITS = {}
for i in range(10):
    _DIGITS[chr(0x0660 + i)] = str(i)
    _DIGITS[chr(0x06F0 + i)] = str(i)

# A filename/path token: word chars (incl. Arabic), - _ . / ~ and an
# extension. Trailing sentence punctuation is stripped afterwards.
FILE_RE = re.compile(
    r"(?<![\w./~-])((?:~?/)?(?:[\w~.-]+/)*[\w~-]+\.[A-Za-z][A-Za-z0-9]{0,11})(?![\w])",
    re.UNICODE,
)
# A declared size: number (grouped with , or Arabic thousands sep or
# narrow spaces) followed by an explicit byte unit.
SIZE_RE = re.compile(
    r"(?<![\w.,])([0-9٠-٩۰-۹][0-9٠-٩۰-۹,٬]*?)\s*"
    r"(بايت|bytes?|Bytes?|BYTES?)(?![\w])"
)
PURE_NUM_RE = re.compile(r"^[0-9٠-٩۰-۹][0-9٠-٩۰-۹,٬]*$")


def norm_number(raw):
    s = "".join(_DIGITS.get(c, c) for c in raw)
    s = re.sub(r"[,٬ ]", "", s)
    return int(s) if s.isdigit() else None


def visible_lines(text):
    """Yield (lineno, line) with hidden markup removed.

    Fenced code (even unclosed), blockquotes and HTML comments do
    not declare sizes. Inline code is visible formatting (delivery
    reports backtick filenames), so its content still declares.
    """
    in_fence = False
    in_comment = False
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if stripped.startswith(">"):
            continue
        # HTML comments, possibly spanning lines.
        out = []
        i = 0
        while i < len(line):
            if in_comment:
                end = line.find("-->", i)
                if end == -1:
                    i = len(line)
                else:
                    in_comment = False
                    i = end + 3
            else:
                start = line.find("<!--", i)
                if start == -1:
                    out.append(line[i:])
                    i = len(line)
                else:
                    out.append(line[i:start])
                    in_comment = True
                    i = start + 4
        line = "".join(out)
        # Inline code is visible: drop only the backticks.
        line = line.replace("`", " ")
        yield lineno, line


def declarations(text):
    """Return list of (file, declared_bytes, lineno)."""
    found = []
    pending_file = None  # last file on previous line, size may wrap over
    for lineno, line in visible_lines(text):
        if not line.strip():
            pending_file = None
            continue
        # Arabic clitics stick to Latin filenames: وbeta.md, بـalpha.txt
        files = [(m.start(), m.end(),
                  re.sub(r"^[وفبل]ـ?(?=[A-Za-z])", "", m.group(1).rstrip(".")))
                 for m in FILE_RE.finditer(line)]
        sizes = []
        for m in SIZE_RE.finditer(line):
            val = norm_number(m.group(1))
            if val is not None:
                sizes.append((m.start(), m.end(), val))
        if not sizes and line.strip().startswith("|"):
            # Table row: | file | 1234 |  (pure-number cell, no unit)
            cells = [c.strip().strip("*` ") for c in line.strip().strip("|").split("|")]
            nums = [norm_number(c) for c in cells if PURE_NUM_RE.match(c)]
            nums = [n for n in nums if n is not None]
            if files and len(nums) == 1 and len(files) == 1:
                found.append((files[0][2], nums[0], lineno))
            continue
        for s_start, s_end, val in sizes:
            before = [f for f in files if f[1] <= s_start]
            after = [f for f in files if f[0] >= s_end]
            if before:
                chosen = before[-1]
            elif pending_file is not None and not line[:s_start].strip(" ‏-•*"):
                # Size opens the line: it belongs to the file that
                # ended the previous line, not a later file here.
                found.append((pending_file, val, lineno))
                continue
            elif after:
                chosen = after[0]
            elif pending_file is not None:
                # Wrapped declaration: file ended the previous line,
                # its size starts this one.
                found.append((pending_file, val, lineno))
                continue
            else:
                continue  # a size with no file declares nothing
            found.append((chosen[2], val, lineno))
        # A file with no size after it may take a wrapped size next line.
        trailing = [f for f in files
                    if not any(s[0] >= f[1] for s in sizes)]
        pending_file = trailing[-1][2] if trailing else None
    return found


def check(report_path, base):
    try:
        with open(report_path, "rb") as fh:
            text = fh.read().decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    decls = declarations(text)
    findings = []
    if not decls:
        findings.append({"code": PREFIX + "NO_DECLARATIONS", "report": report_path})
        return findings
    by_file = {}
    for name, val, lineno in decls:
        by_file.setdefault(name, []).append((val, lineno))
    base_real = os.path.realpath(base)
    for name in sorted(by_file):
        entries = by_file[name]
        declared_values = sorted({v for v, _ in entries})
        first_line = min(l for _, l in entries)
        if len(declared_values) > 1:
            findings.append({
                "code": PREFIX + "CONFLICTING_DECLARATIONS",
                "file": name, "declared": declared_values, "line": first_line,
            })
        declared = declared_values[0]
        target = os.path.realpath(os.path.join(base_real, name))
        if os.path.isabs(name) or name.startswith("~/") or not (
            target == base_real or target.startswith(base_real + os.sep)
        ):
            findings.append({
                "code": PREFIX + "PATH_ESCAPES_BASE",
                "file": name, "declared": declared, "line": first_line,
            })
            continue
        if not os.path.isfile(target):
            findings.append({
                "code": PREFIX + "FILE_MISSING",
                "file": name, "declared": declared, "line": first_line,
            })
            continue
        actual = os.path.getsize(target)
        for val in declared_values:
            if val != actual:
                line = min(l for v, l in entries if v == val)
                findings.append({
                    "code": PREFIX + "SIZE_MISMATCH",
                    "file": name, "declared": val, "actual": actual, "line": line,
                })
    findings.sort(key=lambda f: (f.get("line", 0), f["code"], f.get("file", "")))
    return findings


def main(argv=None):
    parser = argparse.ArgumentParser(add_help=True)
    parser.add_argument("reports", nargs="*")
    parser.add_argument("--base", default=None,
                        help="directory declared paths resolve against "
                             "(default: each report's directory)")
    try:
        args = parser.parse_args(argv)
    except SystemExit:
        print(json.dumps([{"code": "INPUT_UNREADABLE"}]))
        return 2
    if not args.reports or (args.base is not None and not os.path.isdir(args.base)):
        print(json.dumps([{"code": "INPUT_UNREADABLE"}]))
        return 2
    all_findings = []
    for report in args.reports:
        base = args.base if args.base is not None else (
            os.path.dirname(os.path.abspath(report)))
        result = check(report, base)
        if result is None:
            print(json.dumps([{"code": "INPUT_UNREADABLE", "report": report}]))
            return 2
        all_findings.extend(result)
    print(json.dumps(all_findings, ensure_ascii=False, indent=2))
    return 1 if all_findings else 0


if __name__ == "__main__":
    sys.exit(main())
