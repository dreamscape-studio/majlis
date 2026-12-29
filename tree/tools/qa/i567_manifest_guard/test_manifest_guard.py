#!/usr/bin/env python3
"""Planted tests for manifest_guard.check (plain main, no framework)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from manifest_guard import check

H = "a" * 64
H2 = "0123456789abcdef" * 4

CASES = [
    ("clean two spaces", f"{H}  file.txt\n", 0, None),
    ("clean binary marker", f"{H} *file.txt\n", 0, None),
    ("clean single space", f"{H} file.txt\n", 0, None),
    ("clean filename with spaces", f"{H}  my report final.md\n", 0, None),
    ("clean uppercase hash", f"{'A' * 64}  file.txt\n", 0, None),
    ("clean two entries", f"{H}  a.txt\n{H2}  b.txt\n", 0, None),
    ("comments and blanks ignored", f"# manifest\n\n{H}  a.txt\n", 0, None),
    ("crlf clean", f"{H}  a.txt\r\n", 0, None),
    ("extra size field", f"{H} 1234 file.txt\n", 1, "EXTRA_SIZE_FIELD"),
    ("extra size two spaces", f"{H}  1234  file.txt\n", 1, "EXTRA_SIZE_FIELD"),
    ("extra size with bytes word", f"{H} 1234 bytes file.txt\n", 1, "EXTRA_SIZE_FIELD"),
    ("extra size arabic bytes", f"{H} 1234 بايت file.txt\n", 1, "EXTRA_SIZE_FIELD"),
    ("extra size second line", f"{H}  a.txt\n{H2} 99 b.txt\n", 1, "line=2 EXTRA_SIZE_FIELD"),
    ("short hash", f"{'a' * 63}  file.txt\n", 1, "INVALID_HASH"),
    ("non hex hash", f"{'g' * 64}  file.txt\n", 1, "INVALID_HASH"),
    ("missing filename", f"{H}\n", 1, "MISSING_FILENAME"),
    ("missing filename spaces", f"{H}   \n", 1, "MISSING_FILENAME"),
    ("not a checksum line", "hello world this is prose\n", 1, "INVALID_HASH"),
    ("single word line", "lonely\n", 1, "MALFORMED_LINE"),
    ("empty manifest", "", 1, "EMPTY_MANIFEST"),
    ("comments only", "# nothing here\n\n", 1, "EMPTY_MANIFEST"),
    ("numeric filename alone", f"{H}  1234\n", 0, None),
]


def main():
    passed = failed = 0
    for name, text, want_code, want_fragment in CASES:
        code, messages = check(text)
        joined = " ".join(messages)
        ok = code == want_code and (want_fragment is None or want_fragment in joined)
        print(("ok " if ok else "FAIL ") + name)
        if ok:
            passed += 1
        else:
            failed += 1
            print(f"  want code={want_code} fragment={want_fragment!r} got code={code} {messages}")
    print(f"RESULT passed={passed} failed={failed}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
