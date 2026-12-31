#!/usr/bin/env python3
"""Pre-push gate (Q2): SBOM must match the CURRENT final tree, shipped-only.
Fails (exit 1) on: stale source hash, version/hash drift vs pubspec.lock,
dev-only package present, shipped package missing, hash-or-reason missing,
CDX/SPDX disagreement. --self-test plants each defect in memory and requires
the gate to reject it (a gate that cannot fail is not a gate)."""
import copy, hashlib, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_sbom import OUT, TREE, INPUTS, parse_pubspec_lock, sha256

def check(cdx, spdx, manifest, lock, shipped, dev_only, cur_hashes):
    errs = []
    for rel in INPUTS:
        if manifest["source_sha256"].get(f"tree/{rel}") != cur_hashes[rel]:
            errs.append(f"stale source hash: tree/{rel}")
    comps = {c["name"]: c for c in cdx["components"] if c.get("purl")}
    if set(comps) != shipped:
        errs.append(f"CDX shipped set drift: missing={sorted(shipped-set(comps))} "
                    f"extra={sorted(set(comps)-shipped)}")
    for n in sorted(set(comps) & shipped):
        e, c = lock[n], comps[n]
        if c["version"] != e["version"]:
            errs.append(f"{n}: version {c['version']} != lock {e['version']}")
        if "sha256" in e:
            got = [h["content"] for h in c.get("hashes", []) if h["alg"] == "SHA-256"]
            if got != [e["sha256"]]:
                errs.append(f"{n}: sha256 != current pubspec.lock hash")
        elif not any(p["name"] == "majlis:no-hash-reason" for p in c.get("properties", [])):
            errs.append(f"{n}: no hash and no explicit no-hash reason")
    leaked = sorted(set(comps) & set(dev_only))
    if leaked:
        errs.append(f"dev-only packages leaked into shipped SBOM: {leaked}")
    spdx_pub = {p["name"] for p in spdx["packages"]
                if p["SPDXID"].startswith("SPDXRef-pub-")}
    if spdx_pub != shipped:
        errs.append("SPDX shipped set != CDX shipped set")
    if manifest["counts"]["shipped_pub"] != len(shipped):
        errs.append("manifest shipped count drift")
    return errs

def load():
    lock = parse_pubspec_lock((TREE / "app/pubspec.lock").read_text())
    lock.pop("__sdks__", None)
    graph = json.loads((TREE / "app/.dart_tool/package_graph.json").read_text())
    edges = {p["name"]: p.get("dependencies", []) for p in graph["packages"]}
    shipped, stack = set(), list(edges["majlis_app"])
    while stack:
        n = stack.pop()
        if n not in shipped:
            shipped.add(n); stack += edges.get(n, [])
    return (json.loads((OUT / "sbom.cdx.json").read_text()),
            json.loads((OUT / "sbom.spdx.json").read_text()),
            json.loads((OUT / "sbom-manifest.json").read_text()),
            lock, shipped, sorted(set(lock) - shipped),
            {rel: sha256(TREE / rel) for rel in INPUTS})

def main():
    cdx, spdx, manifest, lock, shipped, dev_only, cur = load()
    if "--self-test" in sys.argv:
        cases = {}
        c = copy.deepcopy(cdx); c["components"] = [x for x in c["components"]
            if x["name"] != "go_router"]; cases["missing shipped package"] = (c, spdx, manifest)
        c = copy.deepcopy(cdx)
        for x in c["components"]:
            if x["name"] == "go_router": x["hashes"][0]["content"] = "0" * 64
        cases["planted wrong hash"] = (c, spdx, manifest)
        c = copy.deepcopy(cdx)
        c["components"].append({"type": "library", "name": "flutter_test",
            "version": lock["flutter_test"]["version"], "purl": "pkg:pub/flutter_test@0"})
        cases["dev-only leak"] = (c, spdx, manifest)
        m = copy.deepcopy(manifest)
        m["source_sha256"]["tree/app/pubspec.lock"] = "0" * 64
        cases["stale source hash"] = (cdx, spdx, m)
        c = copy.deepcopy(cdx)
        for x in c["components"]:
            if x["name"] == "sky_engine": x["properties"] = []
        cases["sdk hash-or-reason removed"] = (c, spdx, manifest)
        failed = 0
        for name, (a, b, m) in cases.items():
            errs = check(a, b, m, lock, shipped, dev_only, cur)
            print(f"planted[{name}]: {'REJECTED' if errs else 'ACCEPTED (GATE BROKEN)'}"
                  + (f" — {errs[0]}" if errs else ""))
            failed += not errs
        base = check(cdx, spdx, manifest, lock, shipped, dev_only, cur)
        print(f"clean SBOM: {'PASS' if not base else 'FAIL ' + str(base)}")
        return 1 if (failed or base) else 0
    errs = check(cdx, spdx, manifest, lock, shipped, dev_only, cur)
    for e in errs:
        print("FAIL:", e)
    print(f"check_sbom: {'PASS' if not errs else 'FAIL'} "
          f"(shipped={len(shipped)} dev-excluded={len(dev_only)})")
    return 1 if errs else 0

if __name__ == "__main__":
    sys.exit(main())
