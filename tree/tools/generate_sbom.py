#!/usr/bin/env python3
"""Q2: regenerate the SHIPPED Majlis SBOM in-repo (tree/docs/).

Sources ONLY (final tree inputs, read-only):
  tree/app/pubspec.yaml + pubspec.lock          (versions + sha256 per package)
  tree/app/.dart_tool/package_graph.json        (dependency edges; validated:
                                                 package set == lock set + root)
  tree/package.json + package-lock.json         (npm: all dev -> excluded)
  tree/relay/package.json, tree/connectors/package.json (no runtime deps)
  tree/core-rust/Cargo.toml + Cargo.lock        (no dependencies)
  tree/docs/THIRD-PARTY-LICENCES.md             (licences stated in-tree only)
Shipped = reachable from majlis_app direct-main roots in the pub graph,
plus first-party shipped components. Dev-only packages are excluded and
named in the report, never silently dropped.
Outputs (tree/docs/ only): sbom.cdx.json, sbom.spdx.json, SBOM.md,
sbom-manifest.json. Deterministic except the recorded generation timestamp;
serial/namespace are uuid5 over the current source-file hashes.
"""
import hashlib, json, re, subprocess, sys, uuid
from datetime import datetime, timezone
from pathlib import Path

TREE = Path(__file__).resolve().parent.parent
MAJLIS = TREE.parent
OUT = TREE / "docs"

INPUTS = [
    "app/pubspec.yaml", "app/pubspec.lock", "app/.dart_tool/package_graph.json",
    "package.json", "package-lock.json", "relay/package.json",
    "connectors/package.json", "core-rust/Cargo.toml", "core-rust/Cargo.lock",
    "docs/THIRD-PARTY-LICENCES.md", "BUILD-FACTS.md",
]

# Licences stated in tree/docs/THIRD-PARTY-LICENCES.md (direct deps only).
# Anything not stated in the final tree stays NOASSERTION - not imported.
LICENCES = {
    "flutter_secure_storage": "BSD-3-Clause",
    "go_router": "BSD-3-Clause",
    "material_ui": "BSD-3-Clause",
    "cupertino_icons": "MIT",
}

def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def parse_pubspec_lock(text: str) -> dict:
    """Minimal parser for the exact pubspec.lock shape in this tree."""
    pkgs, cur = {}, None
    in_pkgs = False
    for line in text.splitlines():
        if line == "packages:":
            in_pkgs = True; continue
        if line == "sdks:":
            in_pkgs = False
            pkgs["__sdks__"] = {}
            cur = "__sdks__"; continue
        m = re.match(r"^  ([A-Za-z0-9_]+):$", line)
        if in_pkgs and m:
            cur = m.group(1); pkgs[cur] = {}; continue
        if cur == "__sdks__":
            m = re.match(r'^  (\w+): "?([^"]+)"?$', line)
            if m: pkgs["__sdks__"][m.group(1)] = m.group(2)
            continue
        if cur and in_pkgs:
            m = re.match(r'^    dependency: "?([^"]+)"?$', line)
            if m: pkgs[cur]["dependency"] = m.group(1)
            m = re.match(r"^      sha256: \"?([0-9a-f]{64})\"?$", line)
            if m: pkgs[cur]["sha256"] = m.group(1)
            m = re.match(r"^    source: (\w+)$", line)
            if m: pkgs[cur]["source"] = m.group(1)
            m = re.match(r'^    version: "([^"]+)"$', line)
            if m: pkgs[cur]["version"] = m.group(1)
    return pkgs

def main() -> int:
    hashes = {rel: sha256(TREE / rel) for rel in INPUTS}
    head = subprocess.run(["git", "-C", str(MAJLIS), "rev-parse", "HEAD"],
                          capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", str(MAJLIS), "status", "--porcelain",
                            "--"] + [f"tree/{rel}" for rel in INPUTS],
                           capture_output=True, text=True).stdout.strip()
    if dirty:
        print("REFUSE: SBOM input files are dirty vs HEAD; commit inputs first")
        print(dirty); return 2

    lock = parse_pubspec_lock((TREE / "app/pubspec.lock").read_text())
    sdks = lock.pop("__sdks__", {})
    graph = json.loads((TREE / "app/.dart_tool/package_graph.json").read_text())
    edges = {p["name"]: p.get("dependencies", []) for p in graph["packages"]}
    if set(edges) != set(lock) | {"majlis_app"}:
        print("REFUSE: package_graph set != pubspec.lock set + root "
              f"(graph-only={sorted(set(edges)-set(lock)-{'majlis_app'})} "
              f"lock-only={sorted(set(lock)-set(edges))})")
        return 2

    shipped, stack = set(), list(edges["majlis_app"])
    while stack:
        n = stack.pop()
        if n not in shipped:
            shipped.add(n); stack += edges.get(n, [])
    dev_only = sorted(set(lock) - shipped)

    npm_lock = json.loads((TREE / "package-lock.json").read_text())
    npm_pkgs = {k: v for k, v in npm_lock["packages"].items() if k}
    npm_shipped = {k: v for k, v in npm_pkgs.items() if not v.get("dev")}
    if npm_shipped:
        print(f"REFUSE: unexpected shipped npm packages {sorted(npm_shipped)}; "
              "extend generator deliberately"); return 2
    for rel in ("relay/package.json", "connectors/package.json"):
        if json.loads((TREE / rel).read_text()).get("dependencies"):
            print(f"REFUSE: {rel} gained runtime dependencies"); return 2
    cargo = (TREE / "core-rust/Cargo.toml").read_text()
    if re.search(r"\[dependencies\]\s*\n\s*\S", cargo):
        print("REFUSE: core-rust gained dependencies"); return 2

    components = []
    for name in sorted(shipped):
        e = lock[name]
        c = {"name": name, "version": e["version"], "source": e["source"],
             "dependency": e["dependency"],
             "licence": LICENCES.get(name, "NOASSERTION"),
             "purl": f"pkg:pub/{name}@{e['version']}"}
        if "sha256" in e:
            c["sha256"] = e["sha256"]
        else:
            c["no_hash_reason"] = "sdk source; pubspec.lock records no sha256"
        components.append(c)

    first_party = [
        {"name": "majlis_app", "version": "1.0.0+1", "kind": "application",
         "licence": "AGPL-3.0-only", "source": "app/pubspec.yaml"},
        {"name": "majlis-relay", "version": "0.1.0", "kind": "application",
         "licence": "AGPL-3.0-only", "source": "relay/package.json",
         "note": "zero runtime dependencies (package.json)"},
        {"name": "@majlis/connectors", "version": "0.1.0", "kind": "library",
         "licence": "AGPL-3.0-only", "source": "connectors/package.json",
         "note": "zero dependencies (package.json)"},
        {"name": "majlis-core", "version": "0.1.0", "kind": "library",
         "licence": "AGPL-3.0-only", "source": "core-rust/Cargo.toml",
         "note": "zero dependencies (Cargo.toml/Cargo.lock)"},
        {"name": "majlis-e2ee-envelope", "version": "unversioned-in-tree",
         "kind": "library", "licence": "AGPL-3.0-only", "source": "e2ee/src/envelope.ts",
         "note": "platform WebCrypto only; no dependency (docs/THIRD-PARTY-LICENCES.md)"},
        {"name": "majlis-core-python", "version": "unversioned-in-tree",
         "kind": "library", "licence": "AGPL-3.0-only", "source": "core/majlis_core.py",
         "note": "Python standard library only (dataclasses, enum)"},
    ]

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    serial = str(uuid.uuid5(uuid.NAMESPACE_URL,
                 "majlis-sbom:" + head + ":" + ":".join(hashes[k] for k in INPUTS)))

    cdx = {
        "bomFormat": "CycloneDX", "specVersion": "1.5",
        "serialNumber": f"urn:uuid:{serial}", "version": 1,
        "metadata": {
            "timestamp": now,
            "tools": [{"vendor": "DreamScape Studio", "name": "tree/tools/generate_sbom.py",
                       "version": "1"}],
            "component": {"type": "application", "name": "Majlis",
                          "bom-ref": "majlis", "version": "1.0.0+1",
                          "licenses": [{"license": {"id": "AGPL-3.0-only"}}]},
            "properties": [
                {"name": "majlis:git-head", "value": head},
                {"name": "majlis:scope", "value": "shipped-only; dev-only excluded and named in SBOM.md"},
                {"name": "majlis:sdk-constraints", "value": json.dumps(sdks, sort_keys=True)},
            ] + [{"name": f"majlis:source-sha256:{rel}", "value": hashes[rel]}
                 for rel in INPUTS],
        },
        "components": [
            {"type": c["kind"], "name": c["name"], "version": c["version"],
             "bom-ref": f"first-party:{c['name']}",
             "licenses": [{"license": {"id": c["licence"]}}],
             "properties": [{"name": "majlis:source", "value": c["source"]}] +
                           ([{"name": "majlis:note", "value": c["note"]}] if "note" in c else [])}
            for c in first_party
        ] + [
            {"type": "library", "name": c["name"], "version": c["version"],
             "bom-ref": c["purl"], "purl": c["purl"], "scope": "required",
             **({"hashes": [{"alg": "SHA-256", "content": c["sha256"]}]} if "sha256" in c else {}),
             **({"licenses": [{"license": {"id": c["licence"]}}]} if c["licence"] != "NOASSERTION" else {}),
             "properties": [
                 {"name": "majlis:dependency", "value": c["dependency"]},
                 {"name": "majlis:source", "value": c["source"]},
                 {"name": "majlis:licence", "value": c["licence"]},
             ] + ([{"name": "majlis:no-hash-reason", "value": c["no_hash_reason"]}]
                  if "no_hash_reason" in c else [])}
            for c in components
        ],
        "dependencies": [
            {"ref": "majlis", "dependsOn": [f"first-party:{c['name']}" for c in first_party]},
            {"ref": "first-party:majlis_app",
             "dependsOn": [f"pkg:pub/{n}@{lock[n]['version']}" for n in edges["majlis_app"]]},
        ] + [
            {"ref": f"pkg:pub/{n}@{lock[n]['version']}",
             "dependsOn": [f"pkg:pub/{d}@{lock[d]['version']}" for d in edges[n] if d in shipped]}
            for n in sorted(shipped)
        ],
    }
    (OUT / "sbom.cdx.json").write_text(json.dumps(cdx, indent=2, sort_keys=True) + "\n")

    spdx_pkgs = []
    for c in first_party:
        spdx_pkgs.append({
            "SPDXID": "SPDXRef-first-party-" + re.sub(r"[^A-Za-z0-9.-]", "-", c["name"]),
            "name": c["name"], "versionInfo": c["version"],
            "downloadLocation": "NOASSERTION", "filesAnalyzed": False,
            "licenseConcluded": c["licence"], "supplier": "Organization: DreamScape Studio",
            "comment": c.get("note", c["source"])})
    for c in components:
        p = {"SPDXID": "SPDXRef-pub-" + c["name"], "name": c["name"],
             "versionInfo": c["version"], "downloadLocation": "NOASSERTION",
             "filesAnalyzed": False, "licenseConcluded": c["licence"],
             "externalRefs": [{"referenceCategory": "PACKAGE-MANAGER",
                               "referenceType": "purl", "referenceLocator": c["purl"]}]}
        if "sha256" in c:
            p["checksums"] = [{"algorithm": "SHA256", "checksumValue": c["sha256"]}]
        else:
            p["comment"] = c["no_hash_reason"]
        spdx_pkgs.append(p)
    spdx = {
        "spdxVersion": "SPDX-2.3", "dataLicense": "CC0-1.0",
        "SPDXID": "SPDXRef-DOCUMENT", "name": "Majlis shipped SBOM",
        "documentNamespace": f"https://dreamscape-studio.invalid/majlis/sbom/{serial}",
        "creationInfo": {"created": now,
                         "creators": ["Tool: tree/tools/generate_sbom.py-1"]},
        "comment": f"Shipped-only, from final tree at git HEAD {head}; "
                   "source-file sha256 values are in sbom-manifest.json.",
        "packages": spdx_pkgs,
        "hasExtractedLicensingInfos": [],
    }
    (OUT / "sbom.spdx.json").write_text(json.dumps(spdx, indent=2, sort_keys=True) + "\n")

    lines = [
        "# Majlis shipped SBOM", "",
        f"Generated {now} from the final tree only (SBOM inputs clean vs git HEAD "
        f"`{head}`); inputs unmodified. Shipped = pub packages reachable from "
        "`majlis_app` direct-main roots in `app/.dart_tool/package_graph.json` "
        "(validated: graph set == `pubspec.lock` set + root), plus first-party "
        "components. Versions and SHA-256 are copied from the current "
        "`app/pubspec.lock`; licences only where the final tree states them "
        "(`docs/THIRD-PARTY-LICENCES.md`), otherwise `NOASSERTION`.", "",
        f"SDK constraints in lock: `{json.dumps(sdks, sort_keys=True)}`.", "",
        f"## Shipped pub packages ({len(components)})", "",
        "| Package | Version | Kind | Licence (in-tree) | SHA-256 (pubspec.lock) |",
        "| --- | --- | --- | --- | --- |",
    ]
    for c in components:
        h = c["sha256"] if "sha256" in c else "— " + c["no_hash_reason"]
        lines.append(f"| {c['name']} | {c['version']} | {c['dependency']} | "
                     f"{c['licence']} | {h} |")
    lines += ["", f"## First-party shipped components ({len(first_party)})", "",
              "| Component | Version | Source in tree | Note |", "| --- | --- | --- | --- |"]
    for c in first_party:
        lines.append(f"| {c['name']} | {c['version']} | `{c['source']}` | {c.get('note','')} |")
    lines += ["", "## Excluded as not shipped (named, not dropped)", "",
              f"- Dev-only pub packages ({len(dev_only)}): " +
              ", ".join(f"{n} {lock[n]['version']}" for n in dev_only) + ".",
              "- npm packages (all `dev: true` in `package-lock.json`): " +
              ", ".join(f"{k.removeprefix('node_modules/')} {v['version']}"
                        for k, v in sorted(npm_pkgs.items())) + ".",
              "- `tools/qa/**`, `docs/`, `evidence/`, tests: not shipped.",
              "- Trialled/not-embedded candidates in `docs/THIRD-PARTY-LICENCES.md` "
              "(iroh, centrifugo, powersync, driver.js, Glimmer, Silero, RNNoise, "
              "whisper.cpp): not in the tree's dependency closure, excluded.", "",
              "## Current source hashes (measured at generation)", "",
              "| Tree file | SHA-256 |", "| --- | --- |"]
    lines += [f"| `tree/{rel}` | {hashes[rel]} |" for rel in INPUTS]
    lines += ["", "## NOT TESTED / limits", "",
              "- No build was run; whether every closure package (incl. native/build "
              "hooks such as `hooks`, `code_assets`, `objective_c`, `jni`) lands in a "
              "given platform binary is NOT TESTED.",
              "- Transitive licences are not stated in the final tree: `NOASSERTION` "
              "until read from each package at release time.",
              "- SDK packages (`flutter`, `flutter_localizations`, `flutter_web_plugins`, "
              "`sky_engine`) carry version `0.0.0` and no hash in the lock; the SDK "
              "constraint above is the pin the tree records.",
              "- `material_ui` / `cupertino_icons` are direct-main (shipped closure) "
              "even though the 2026-12-27 in-tree audit found no import.", ""]
    (OUT / "SBOM.md").write_text("\n".join(lines))

    manifest = {
        "lane": "Q2 in-repo SBOM", "generated_utc": now,
        "git_head": head, "tree_dirty": False, "serial_uuid": serial,
        "source_sha256": {f"tree/{rel}": hashes[rel] for rel in INPUTS},
        "counts": {"shipped_pub": len(components),
                   "shipped_pub_with_sha256": sum("sha256" in c for c in components),
                   "shipped_pub_sdk_no_hash": sum("sha256" not in c for c in components),
                   "first_party": len(first_party),
                   "dev_only_pub_excluded": len(dev_only),
                   "npm_dev_excluded": len(npm_pkgs),
                   "lock_total_pub": len(lock)},
        "dev_only_pub_excluded": dev_only,
        "outputs_sha256": {f: sha256(OUT / f)
                           for f in ("sbom.cdx.json", "sbom.spdx.json", "SBOM.md")},
        "not_tested": ["platform binary contents (no build run)",
                       "transitive licence texts (not stated in final tree)"],
    }
    (OUT / "sbom-manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps(manifest["counts"], sort_keys=True))
    print("head", head, "serial", serial)
    return 0

if __name__ == "__main__":
    sys.exit(main())
