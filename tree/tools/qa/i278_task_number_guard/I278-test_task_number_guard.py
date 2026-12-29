#!/usr/bin/env python3
"""Tests for I278-task_number_guard.py. Run: python3 I278-test_task_number_guard.py"""
import json
import subprocess
import sys
import time
import pathlib

HERE = pathlib.Path(__file__).parent
GUARD = HERE / "I278-task_number_guard.py"
CASES = []


def run(text, *extra):
    if isinstance(text, str):
        text = text.encode()
    p = subprocess.run([sys.executable, str(GUARD), "-", *extra],
                       input=text, capture_output=True)
    # stdout must always be one JSON object; stderr must stay empty.
    assert not p.stderr, p.stderr[:400]
    return p.returncode, json.loads(p.stdout)


def case(name, text, want_code, want_rule=None, *extra):
    code, out = run(text, *extra)
    rules = [v["rule"] for v in out.get("violations", [])]
    ok = code == want_code and (want_rule is None or want_rule in rules)
    CASES.append(ok)
    print(f"{'PASS' if ok else 'FAIL'} {name}: exit={code} rules={rules[:4]}")


def timed(name, text, want_code, want_rule=None, budget=10.0):
    t0 = time.time()
    code, out = run(text)
    dt = time.time() - t0
    rules = [v["rule"] for v in out.get("violations", [])]
    ok = code == want_code and dt < budget and (want_rule is None or want_rule in rules)
    CASES.append(ok)
    print(f"{'PASS' if ok else 'FAIL'} {name}: exit={code} {dt:.2f}s "
          f"present={len(out.get('present', []))} violations={len(rules)}")


# --- I-277 regression subset (contract unchanged) ---
case("seeded-duplicate-I262",
     "I262-MUSE13-DELIVERY.md\nI262-MUSE14-DELIVERY.md\n", 1, "R-DUPLICATE")
case("seeded-duplicate-I263",
     json.dumps({"deliveries": [{"task": "I-263", "owner": "Muse 15"},
                                 {"task": "I-263", "owner": "Muse 20"}]}),
     1, "R-DUPLICATE")
case("clean-control", "I-261\nI-262\nI-263\nI-264\n", 0)
case("clean-manifest-same-owner",
     "I262-MUSE13-guard.py\nI262-MUSE13-README.md\nI263-MUSE15-DELIVERY.md\n", 0)
case("clean-sha-manifest",
     "a" * 64 + "  I262-README.md\n" + "b" * 64 + "  I262-MANIFEST.sha256\n"
     + "c" * 64 + "  I263-README.md\n", 0)
case("bare-duplicate", "I-262\nI-262\n", 1, "R-DUPLICATE")
case("undeclared-gap", "I-261\nI-263\n", 1, "R-GAP")
case("declared-gap-passes", "I-261\nI-263\ndeclared_gap: I-262\n", 0)
case("gap-declared-but-present", "I-261\nI-262\ndeclared_gap: I-262\n",
     1, "R-GAP-PRESENT")
case("empty", "", 2)
case("no-id-entry", "README.md\n", 1, "R-NO-ID")
case("noncanonical", "I-0262\n", 1, "R-NONCANONICAL")
case("multi-id-entry", "I-262-I-263-DELIVERY.md\n", 1, "R-MULTI-ID")
case("reserved-gate-ignored", "I-00\nI-262\nI-263\n", 0)
case("bad-json", "{not json", 2)
case("mixed-unattributed-attributed",
     "I262-DELIVERY.md\nI262-MUSE14-DELIVERY.md\n", 1, "R-DUPLICATE")
case("declared-gaps-not-list",
     json.dumps({"deliveries": ["I-261", "I-263"], "declared_gaps": "foo"}), 2)
case("range-start-string",
     json.dumps({"deliveries": ["I-262"], "range": {"start": "261", "end": 263}}), 2)
case("owner-not-string",
     json.dumps({"deliveries": [{"task": "I-262", "owner": 14}]}), 2)
case("i0-not-reserved", "I-0\nI-262\n", 1, "R-NONCANONICAL")
case("i000-not-reserved", "I-000\nI-262\n", 1, "R-NONCANONICAL")

# --- I-278 limits near 100000 ---
timed("100k-contiguous-clean",
      "".join(f"I-{n}\n" for n in range(1, 100001)), 0)
timed("100k-bare-duplicates-linear", "I-262\n" * 100000, 1, "R-DUPLICATE")
timed("100k-file-claims-many-owners",
      "".join(f"I262-MUSE{n}-a.py\n" for n in range(1, 100001)), 1, "R-DUPLICATE")
case("100001-entries-rejected",
     "".join(f"I-{n}\n" for n in range(1, 100002)), 2)
case("span-exactly-100000-declared",
     json.dumps({"deliveries": ["I-1", "I-100001"],
                 "declared_gaps": list(range(2, 100001))}), 0)
case("span-100001-rejected", "I-1\nI-100002\n", 1, "R-RANGE")
code, out = run("I-1\nI-100001\n")
ok = code == 1 and len(out["violations"]) == 101 \
    and out["violations"][-1]["rule"] == "R-GAP-SUMMARY" \
    and "99999" in out["violations"][-1]["detail"]
CASES.append(ok)
print(f"{'PASS' if ok else 'FAIL'} gap-violations-capped: exit={code} "
      f"violations={len(out['violations'])}")
case("huge-digit-run-no-traceback", "I-" + "9" * 500 + "\n", 1, "R-NONCANONICAL")
case("digit-run-5000-entry-too-long", "I-" + "9" * 5000 + "\n", 1, "R-ENTRY-TOO-LONG")
case("ten-digit-number", "I-1234567890\n", 1, "R-NONCANONICAL")
case("nine-digit-number-clean", "I-123456789\n", 0)
case("entry-too-long", "I-262-" + "a" * 5000 + ".md\n", 1, "R-ENTRY-TOO-LONG")
case("negative-range-start", "I-262\n", 2, None, "--start", "-2", "--end", "262")
case("zero-range-start", "I-262\n", 2, None, "--start", "0")
case("json-range-start-negative",
     json.dumps({"deliveries": ["I-262"], "range": {"start": -2, "end": 262}}), 2)
case("declared-gap-huge-int",
     json.dumps({"deliveries": ["I-262"], "declared_gaps": [10 ** 20]}), 2)
case("task-int-zero", json.dumps({"deliveries": [{"task": 0}]}), 2)
case("task-int-negative", json.dumps({"deliveries": [{"task": -262}]}), 2)
case("task-float", json.dumps({"deliveries": [{"task": 262.0}]}), 2)
case("task-bool", json.dumps({"deliveries": [{"task": True}]}), 2)
case("input-too-large", b"I-262\n" + b"#" + b"a" * (16 * 1024 * 1024), 2)
case("nul-byte", b"I-262\x00\nI-263\n", 2)
case("invalid-utf8", b"I-262-\xff.md\n", 2)
case("bom-and-crlf-clean", b"\xef\xbb\xbfI-262\r\nI-263\r\n", 0)

# --- I-278 undocumented formats fail closed ---
case("csv-rejected", "I-262,Muse 13\nI-263,Muse 15\n", 1, "R-UNSUPPORTED-FORMAT")
case("semicolon-rejected", "I-262;Muse 13\n", 1, "R-UNSUPPORTED-FORMAT")
case("tab-separated-rejected", "I-262\tMuse 13\n", 1, "R-UNSUPPORTED-FORMAT")
case("url-rejected", "https://example.com/I-262-MUSE13\nI-263\n",
     1, "R-UNSUPPORTED-FORMAT")
case("inline-comment-rejected", "I-262 # done\nI-263\n", 1, "R-UNSUPPORTED-FORMAT")
case("yaml-list-rejected", "- task: I-262\n", 1, "R-UNSUPPORTED-FORMAT")
case("yaml-key-rejected", "task: I-262\n", 1, "R-UNSUPPORTED-FORMAT")
case("ndjson-rejected", '{"task":"I-262"}\n{"task":"I-263"}\n', 2)
case("duplicate-json-keys",
     '{"deliveries":["I-262"],"deliveries":["I-263","I-264"]}', 2)
case("unknown-json-field",
     json.dumps({"deliveries": ["I-262"], "surprise": 1}), 2)
case("two-entry-keys",
     json.dumps({"deliveries": ["I-262"], "files": ["I-263"]}), 2)
case("two-id-keys",
     json.dumps({"deliveries": [{"task": "I-262", "id": "I-263"}]}), 2)
case("unknown-delivery-field",
     json.dumps({"deliveries": [{"task": "I-262", "note": "x"}]}), 2)
case("unknown-range-field",
     json.dumps({"deliveries": ["I-262"],
                 "range": {"start": 262, "end": 262, "step": 1}}), 2)
case("deeply-nested-json", "[" * 5000 + "]" * 5000, 2)
case("arabic-indic-digits-no-id", "I-٢٦٢\nI-٢٦٣\n", 1, "R-NO-ID")
case("owner-huge-digits", "I262-MUSE1234567-a.py\n", 1, "R-UNSUPPORTED-FORMAT")

# --- documented aliases still pass ---
case("alias-lowercase-nodash", "i262\nI-263\n", 0)
case("alias-owner-spellings",
     "I262-MUSE_13-a.py\nI262-muse-13-b.py\nI263-MUSE15-a.py\n", 0)
case("alias-path-entry", "staging/I262-MUSE13-a.py\nstaging/I263-MUSE15-a.py\n", 0)
case("comment-line-clean", "# deliveries\nI-262\nI-263\n", 0)

print(f"{sum(CASES)}/{len(CASES)} passed")
raise SystemExit(0 if all(CASES) else 1)
