#!/usr/bin/env python3
"""Planted tests for indented_guard.check. Plain main, stdlib only."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from indented_guard import check

GOOD = """# Review I-999
Verdict: ACCEPT on the evidence at seq 25413.
ZIP 7045 bytes, tests 24/24, exit 0.
NOT TESTED:
- CI and production wiring.
"""

CASES = [
    ("good", GOOD, 0, "OK indented_guard"),
    # --- I-563 indented code: hidden ---
    ("evidence indented after blank",
     "ACCEPT.\n\n    seq 100, 500 bytes\n\nNOT TESTED: CI.\n",
     1, "MISSING_EVIDENCE"),
    ("evidence indented at start",
     "    seq 100\nACCEPT.\nNOT TESTED: CI.\n",
     1, "MISSING_EVIDENCE"),
    ("verdict indented after blank",
     "Evidence seq 100.\n\n    ACCEPT\n\nNOT TESTED: CI.\n",
     1, "MISSING_VERDICT"),
    ("not tested indented after blank",
     "ACCEPT seq 100.\n\n    NOT TESTED: CI\n",
     1, "MISSING_NOT_TESTED_SECTION"),
    ("not tested body indented after blank",
     "ACCEPT seq 100.\nNOT TESTED:\n\n    CI wiring only\n",
     1, "EMPTY_NOT_TESTED_SECTION"),
    ("blank line does not end indented block",
     "ACCEPT.\n\n    seq 100\n\n    500 bytes\n\nNOT TESTED: CI.\n",
     1, "MISSING_EVIDENCE"),
    ("tab indented evidence",
     "ACCEPT.\n\n\tseq 100\n\nNOT TESTED: CI.\n",
     1, "MISSING_EVIDENCE"),
    ("indented after heading",
     "# Review\n    ACCEPT seq 100\nNOT TESTED: CI.\n",
     1, "MISSING_VERDICT"),
    ("eight spaces in list is code",
     "ACCEPT.\n- item\n        seq 100\nNOT TESTED: CI.\n",
     1, "MISSING_EVIDENCE"),
    ("indented list marker after blank non-list is code",
     "ACCEPT.\n\n    - seq 100\n\nNOT TESTED: CI.\n",
     1, "MISSING_EVIDENCE"),
    # --- visible continuations: not code ---
    ("paragraph continuation indented",
     "ACCEPT on the evidence\n    at seq 100, 500 bytes.\nNOT TESTED: CI.\n",
     0, "OK"),
    ("list continuation indented",
     "ACCEPT.\n- evidence:\n    seq 100, 500 bytes\nNOT TESTED: CI.\n",
     0, "OK"),
    ("nested list marker visible",
     "ACCEPT.\n- outer\n    - seq 100\nNOT TESTED: CI.\n",
     0, "OK"),
    ("loose list continuation after blank",
     "ACCEPT.\n- evidence:\n\n    seq 100, 500 bytes\nNOT TESTED: CI.\n",
     0, "OK"),
    ("not tested body list continuation",
     "ACCEPT seq 100.\nNOT TESTED:\n- CI\n    and wiring\n",
     0, "OK"),
    ("three spaces is not code",
     "ACCEPT.\n\n   seq 100\n\nNOT TESTED: CI.\n",
     0, "OK"),
    ("visible after indented block ends",
     "ACCEPT.\n\n    planted seq 999\n\nReal evidence seq 100.\nNOT TESTED: CI.\n",
     0, "OK"),
    # --- I-561 behaviour retained ---
    ("evidence in fence only",
     "ACCEPT.\n```\nseq 100\n```\nNOT TESTED: CI.\n",
     1, "MISSING_EVIDENCE"),
    ("evidence in quote only",
     "ACCEPT.\n> seq 100\nNOT TESTED: CI.\n",
     1, "MISSING_EVIDENCE"),
    ("evidence inline code only",
     "ACCEPT `seq 100`.\nNOT TESTED: CI.\n",
     1, "MISSING_EVIDENCE"),
    ("evidence html comment",
     "ACCEPT. <!-- seq 100 -->\nNOT TESTED: CI.\n",
     1, "MISSING_EVIDENCE"),
    ("negated verdict only",
     "بلا PASS كلي، الدليل seq 100.\nNOT TESTED: CI.\n",
     1, "MISSING_VERDICT"),
    ("no evidence bare claim",
     "ACCEPT, tested OK.\nNOT TESTED: CI.\n",
     1, "MISSING_EVIDENCE"),
    ("empty not tested",
     "ACCEPT seq 100.\nNOT TESTED:\n",
     1, "EMPTY_NOT_TESTED_SECTION"),
    ("arabic verdict",
     "الحكم: قبول، التسليم seq 100 وZIP ‏500 بايت.\nNOT TESTED: CI.\n",
     0, "OK"),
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
