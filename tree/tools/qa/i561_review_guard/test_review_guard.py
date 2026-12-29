#!/usr/bin/env python3
"""Planted tests for review_guard.check. Plain main, stdlib only."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from review_guard import check

GOOD = """# Review I-999
Verdict: ACCEPT on the evidence at seq 25370.
ZIP 3749 bytes, tests 13/13, exit 0.
NOT TESTED:
- CI and production wiring.
"""

CASES = [
    # (name, text, expected_exit, expected_substring)
    ("good", GOOD, 0, "OK review_guard"),
    ("arabic verdict+evidence", "الحكم: قبول، التسليم seq 100 وZIP ‏500 بايت.\nNOT TESTED: CI.\n", 0, "OK"),
    ("return verdict", "RETURN R1: file report.md lacks a tally.\nNOT TESTED: rerun.\n", 0, "OK"),
    ("sha evidence", "ACCEPT, SHA-256 abc123def456 verified.\nNOT TESTED: CI.\n", 0, "evidence=sha256"),
    ("no verdict", "Looked at seq 100, 500 bytes.\nNOT TESTED: CI.\n", 1, "MISSING_VERDICT"),
    ("negated verdict only", "بلا PASS كلي، الدليل seq 100.\nNOT TESTED: CI.\n", 1, "MISSING_VERDICT"),
    ("no evidence bare claim", "ACCEPT, tested OK and it works.\nNOT TESTED: CI.\n", 1, "MISSING_EVIDENCE"),
    ("no not tested", "ACCEPT at seq 100, 500 bytes.\n", 1, "MISSING_NOT_TESTED_SECTION"),
    ("empty not tested", "ACCEPT at seq 100.\nNOT TESTED:\n", 1, "EMPTY_NOT_TESTED_SECTION"),
    ("punctuation not tested", "ACCEPT at seq 100.\nNOT TESTED: .\n", 1, "EMPTY_NOT_TESTED_SECTION"),
    ("not tested in sentence", "ACCEPT at seq 100. We mention NOT TESTED items here.\n", 1, "MISSING_NOT_TESTED_SECTION"),
    ("evidence in fence only", "ACCEPT.\n```\nseq 100, 500 bytes\n```\nNOT TESTED: CI.\n", 1, "MISSING_EVIDENCE"),
    ("evidence in quote only", "ACCEPT.\n> seq 100, 500 bytes\nNOT TESTED: CI.\n", 1, "MISSING_EVIDENCE"),
    ("evidence inline code only", "ACCEPT `seq 100`.\nNOT TESTED: CI.\n", 1, "MISSING_EVIDENCE"),
    ("evidence in html comment", "ACCEPT. <!-- seq 100 -->\nNOT TESTED: CI.\n", 1, "MISSING_EVIDENCE"),
    ("evidence multiline comment", "ACCEPT.\n<!--\nseq 100\n-->\nNOT TESTED: CI.\n", 1, "MISSING_EVIDENCE"),
    ("evidence only in not tested", "ACCEPT.\nNOT TESTED: seq 100 rerun.\n", 1, "MISSING_EVIDENCE"),
    ("verdict in fence only", "```\nACCEPT seq 100\n```\nEvidence seq 100.\nNOT TESTED: CI.\n", 1, "MISSING_VERDICT"),
    ("not tested in fence only", "ACCEPT seq 100.\n```\nNOT TESTED: CI\n```\n", 1, "MISSING_NOT_TESTED_SECTION"),
    ("not tested body hidden", "ACCEPT seq 100.\nNOT TESTED:\n> CI only in a quote\n", 1, "EMPTY_NOT_TESTED_SECTION"),
    ("heading marker", "ACCEPT seq 100.\n## NOT TESTED\nCI wiring.\n", 0, "OK"),
    ("underscore marker", "ACCEPT seq 100.\nNOT_TESTED: CI.\n", 0, "OK"),
    ("section ends at heading", "ACCEPT seq 100.\nNOT TESTED:\n## Next\nCI.\n", 1, "EMPTY_NOT_TESTED_SECTION"),
    ("all missing", "hello world\n", 1, "MISSING_VERDICT"),
]


def main() -> int:
    failed = 0
    for name, text, want_code, want_sub in CASES:
        code, out = check(text)
        joined = "\n".join(out)
        ok = code == want_code and want_sub in joined
        if not ok:
            failed += 1
            print(f"FAIL {name}: exit={code} want={want_code} out={joined!r}")
        else:
            print(f"ok {name}")
    print(f"RESULT passed={len(CASES) - failed} failed={failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
