#!/usr/bin/env python3
"""I-411 device-layers readiness guard (stdlib, read-only).

Input: JSON declaration(s):
  {"stage": "always"|"final",
   "claimed_count": "0/5",
   "layers": {"github_actions": {"status": "PASS"|"NOT_RUN"|"FAIL",
                                  "evidence": "<non-placeholder reference>"},
              "wasmdroid": {...}, "<final-1>": {...},
              "<final-2>": {...}, "<final-3>": {...}}}

Rules (Leader seq 21378): GitHub Actions + wasmdroid are always required;
the last three layers are final-stage only; the count stays 0/5 until a
layer has actual evidence. A PASS without evidence is rejected, and the
claimed count must equal the number of evidenced PASS layers out of 5.
Exit 0 = ok, 1 = violations, 2 = unreadable/invalid input (fail closed,
dominates a batch). Input text is never echoed; final layers are named
by index only.
"""
import argparse, json, re, sys
from pathlib import Path

ALWAYS = ("github_actions", "wasmdroid")
STATUSES = {"PASS", "NOT_RUN", "FAIL"}
PLACEHOLDERS = {"", "-", "none", "null", "todo", "tbd", "n/a", "na", "pending"}
COUNT_RE = re.compile(r"^([0-5])/5$")


def _no_dupes(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError("duplicate key")
        obj[k] = v
    return obj


def check_text(text):
    """Return (exit_code, [violation codes])."""
    try:
        data = json.loads(text, object_pairs_hook=_no_dupes)
    except Exception:
        return 2, ["INVALID_JSON"]
    if not isinstance(data, dict):
        return 2, ["NOT_AN_OBJECT"]
    codes = []
    stage = data.get("stage")
    if stage not in ("always", "final"):
        codes.append("INVALID_STAGE")
    layers = data.get("layers")
    if not isinstance(layers, dict):
        return 1, codes + ["MISSING_LAYERS"]
    names = list(layers)
    for name in ALWAYS:
        if name not in layers:
            codes.append(f"MISSING_ALWAYS_LAYER:{name}")
    final_names = [n for n in names if n not in ALWAYS]
    if len(names) != 5:
        codes.append(f"LAYER_COUNT_NOT_5:{len(names)}")
    if any(not isinstance(n, str) or not n.strip() for n in final_names):
        codes.append("INVALID_FINAL_LAYER_NAME")
    evidenced_pass = 0
    for idx, name in enumerate(names):
        label = name if name in ALWAYS else f"final_layer_{final_names.index(name)+1}"
        entry = layers[name]
        if not isinstance(entry, dict):
            codes.append(f"INVALID_LAYER_ENTRY:{label}")
            continue
        status = entry.get("status")
        if status not in STATUSES:
            codes.append(f"INVALID_STATUS:{label}")
            continue
        evidence = entry.get("evidence")
        has_evidence = (isinstance(evidence, str)
                        and evidence.strip().lower() not in PLACEHOLDERS
                        and len(evidence.strip()) >= 8)
        if status == "PASS" and not has_evidence:
            codes.append(f"PASS_WITHOUT_EVIDENCE:{label}")
        if status == "PASS" and has_evidence:
            evidenced_pass += 1
        if stage == "always" and name not in ALWAYS and status == "PASS":
            codes.append(f"FINAL_LAYER_EARLY:{label}")
        if stage == "final" and status != "PASS":
            codes.append(f"FINAL_INCOMPLETE:{label}")
    claimed = data.get("claimed_count")
    m = COUNT_RE.match(claimed) if isinstance(claimed, str) else None
    if m is None:
        codes.append("INVALID_CLAIMED_COUNT")
    elif int(m.group(1)) != evidenced_pass:
        codes.append(f"COUNT_MISMATCH:claimed_{m.group(1)}_evidenced_{evidenced_pass}")
    return (1 if codes else 0), codes


def check_path(path):
    p = Path(path)
    try:
        if p.is_dir():
            return 2, ["IS_DIRECTORY"]
        raw = p.read_bytes()
    except OSError:
        return 2, ["UNREADABLE"]
    if not raw.strip():
        return 2, ["EMPTY"]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return 2, ["NOT_UTF8"]
    return check_text(text)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--format", choices=("text", "json"), default="text")
    args = ap.parse_args(argv)
    results, worst = [], 0
    for path in args.paths:
        code, codes = check_path(path)
        worst = max(worst, code)
        results.append({"path": path, "exit": code, "violations": codes})
    if args.format == "json":
        print(json.dumps({"exit": worst, "results": results}, ensure_ascii=False))
    else:
        for r in results:
            print(f"{r['path']}: exit={r['exit']} "
                  + (",".join(r["violations"]) or "OK"))
    return worst


if __name__ == "__main__":
    sys.exit(main())
