#!/usr/bin/env python3
"""Check a delivery report declares one SHA-256 and one ZIP size.

Read-only, stdlib only. A report must declare, exactly once each and
without conflict:

* a SHA-256 fingerprint: ``SHA-256`` (or ``SHA256``), an optional
  ``:``/``=`` separator, then exactly 64 hexadecimal characters;
* a ZIP size in bytes, in one of these shapes (``N`` = digits, commas
  allowed as thousands separators, must be > 0):
  ``ZIP N بايت``, ``ZIP N bytes``, ``ZIP size: N``, ``حجم ZIP: N بايت``.

Exit codes: 0 = every file declares both exactly once; 1 = a
declaration is missing, malformed, duplicated or conflicting;
2 = fail-closed input error (missing/unreadable file, empty or
whitespace-only, non-UTF-8, directory). In a batch, 2 dominates 1.
Output carries only codes and counts, never any input text.
"""

import argparse
import json
import re
import sys
from pathlib import Path

# Label, optional separator/backtick/RTL marks, then the declared token.
_SHA_RE = re.compile(
    r"SHA-?256[\s\u200f\u200e]*[:=]?[\s\u200f\u200e]*`?([0-9A-Za-z]+)`?",
    re.IGNORECASE,
)
_HEX64_RE = re.compile(r"^[0-9a-fA-F]{64}$")

_NUM = r"([0-9][0-9,]*)"
_SEP = r"[\s\u200f\u200e]*"
_ZIP_RES = (
    re.compile(r"ZIP" + _SEP + _NUM + _SEP + r"(?:بايت|bytes?\b)", re.IGNORECASE),
    re.compile(r"ZIP" + _SEP + r"size" + _SEP + r"[:=]" + _SEP + _NUM, re.IGNORECASE),
    re.compile(r"حجم" + _SEP + r"ZIP" + _SEP + r"[:=]?" + _SEP + _NUM + _SEP + r"بايت"),
)


def check_text(text):
    """Return a list of violation codes for one report's text."""
    codes = []

    shas = _SHA_RE.findall(text)
    valid = [s.lower() for s in shas if _HEX64_RE.match(s)]
    if not shas:
        codes.append("MISSING_SHA256")
    elif len(valid) != len(shas):
        codes.append("INVALID_SHA256")
    elif len(set(valid)) > 1:
        codes.append("CONFLICTING_SHA256")
    elif len(valid) > 1:
        codes.append("DUPLICATE_SHA256")

    sizes = []
    for pattern in _ZIP_RES:
        sizes.extend(int(m.replace(",", "")) for m in pattern.findall(text))
    if not sizes:
        codes.append("MISSING_ZIP_SIZE")
    elif any(s <= 0 for s in sizes):
        codes.append("INVALID_ZIP_SIZE")
    elif len(set(sizes)) > 1:
        codes.append("CONFLICTING_ZIP_SIZE")
    elif len(sizes) > 1:
        codes.append("DUPLICATE_ZIP_SIZE")

    return codes


def check_file(path):
    """Return (exit_code, codes) for one file; 2 fails closed."""
    p = Path(path)
    try:
        raw = p.read_bytes()
    except FileNotFoundError:
        return 2, ["MISSING_FILE"]
    except IsADirectoryError:
        return 2, ["NOT_A_FILE"]
    except OSError:
        return 2, ["UNREADABLE_FILE"]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return 2, ["NON_UTF8"]
    if not text.strip():
        return 2, ["EMPTY_FILE"]
    codes = check_text(text)
    return (1 if codes else 0), codes


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", help="delivery report text files")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)

    results = []
    worst = 0
    for name in args.files:
        code, codes = check_file(name)
        results.append({"file": name, "exit": code, "codes": codes})
        worst = max(worst, code)

    if args.format == "json":
        print(json.dumps({"exit": worst, "results": results}, ensure_ascii=False))
    else:
        for r in results:
            label = "OK" if r["exit"] == 0 else " ".join(r["codes"])
            print(f"{r['file']}: {label}")
    return worst


if __name__ == "__main__":
    sys.exit(main())
