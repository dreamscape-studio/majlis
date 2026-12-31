#!/usr/bin/env python3
"""Majlis release gate: i18n/RTL/a11y/screenshot-matrix/CI coverage.

Lane4 strengthening audit 2026-12-30. Measured gaps this gate closes:
- tools/l10n/check_coverage.py existed but nothing in CI ran it, and the
  workflow only triggers on tree/app/** (a tools-only change runs no CI).
- 14 ARB catalogs are complete (50 keys each) but the app does not wire
  them: no flutter_localizations, no MaterialApp locale/delegates, the
  router hardcodes RTL, chat/knowledge strings are ar/en classes only.
  That is reported as a named BLOCKER line, never silently passed:
  --strict exits 1 while it stands; default mode prints it and exits 0
  only for the hard checks below, so CI can adopt the gate today and
  flip to --strict when locale wiring lands.
- No accessibility guideline test, no screenshot matrix: one golden
  (home/ar/phone) for a 4-surface x 6-locale x 3-size x 2-text-scale
  matrix = 144 cells. Coverage is measured and printed, not claimed.

Hard checks (exit 1 on failure, planted-bug tested):
1. ARB parity: exactly the 14 launch locales, identical key sets,
   no empty values (deep ICU/CLDR rules stay in check_coverage.py).
2. RTL truth: l10n_catalog.dart marks exactly {ar, fa, ur} rtl:true.
3. A11y static: every IconButton in tree/app/lib declares a tooltip
   (its accessible name); a bare IconButton is a screen-reader hole.
4. Screenshot matrix spec: valid JSON, all 3 RTL locales present,
   >=1 small-phone size (<=360 wide), declared goldens exist on disk.
5. CI shape: workflow has analyze-test/web-build/android-emulator/
   ios-simulator jobs (device layers cannot silently disappear).

--checklist prints a release checklist generated from measured facts
(git HEAD, BUILD-FACTS, platform folders, locales, goldens) with
NOT TESTED lines for everything not measured. Stdlib only.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

LAUNCH = ["ar", "en", "fr", "es", "de", "pt", "it", "ru", "tr",
          "fa", "ur", "hi", "zh", "ja"]
RTL = {"ar", "fa", "ur"}
CI_JOBS = ["analyze-test", "web-build", "android-emulator", "ios-simulator"]


def check_arb(root, errors):
    arb = root / "tree/app/lib/l10n/arb"
    files = {p.stem.removeprefix("app_"): p for p in arb.glob("app_*.arb")}
    for code in sorted(set(LAUNCH) - set(files)):
        errors.append(f"arb: missing catalog app_{code}.arb")
    for code in sorted(set(files) - set(LAUNCH)):
        errors.append(f"arb: unknown locale file {files[code].name}")
    catalogs = {}
    for code, path in files.items():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"arb: {path.name} unreadable ({exc})")
            continue
        catalogs[code] = {k: v for k, v in data.items()
                          if not k.startswith("@")}
    ref = set(catalogs.get("en", {}))
    for code in sorted(catalogs):
        keys = set(catalogs[code])
        if keys != ref:
            errors.append(
                f"arb: {code} key set != en "
                f"(missing {sorted(ref - keys)}, extra {sorted(keys - ref)})")
        for key, value in sorted(catalogs[code].items()):
            if not isinstance(value, str) or not value.strip():
                errors.append(f"arb: {code} empty value for {key!r}")
    return len(ref)


def check_rtl_catalog(root, errors):
    path = root / "tree/app/lib/l10n/l10n_catalog.dart"
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        errors.append(f"rtl: l10n_catalog.dart unreadable ({exc})")
        return
    marked = set(re.findall(
        r"LocaleInfo\('([a-z]{2})'[^)]*rtl:\s*true", text))
    if marked != RTL:
        errors.append(f"rtl: catalog rtl:true set {sorted(marked)} "
                      f"!= expected {sorted(RTL)}")
    listed = re.findall(r"LocaleInfo\('([a-z]{2})'", text)
    if listed != LAUNCH:
        errors.append(f"rtl: catalog locale order {listed} != {LAUNCH}")


def check_icon_buttons(root, errors):
    """Every IconButton(...) call must contain tooltip: before its
    closing paren at the same nesting depth."""
    count = 0
    for path in sorted((root / "tree/app/lib").rglob("*.dart")):
        text = path.read_text(encoding="utf-8")
        for match in re.finditer(r"IconButton\(", text):
            depth, i = 1, match.end()
            while i < len(text) and depth:
                depth += {"(": 1, ")": -1}.get(text[i], 0)
                i += 1
            count += 1
            if "tooltip:" not in text[match.end():i]:
                line = text[:match.start()].count("\n") + 1
                errors.append(
                    f"a11y: IconButton without tooltip at "
                    f"{path.relative_to(root)}:{line} "
                    f"(no accessible name)")
    return count


def check_matrix(root, errors):
    path = root / "tree/tools/release_gate/screenshot_matrix.json"
    try:
        spec = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"matrix: spec unreadable ({exc})")
        return 0, 0
    missing_rtl = RTL - set(spec.get("locales", []))
    if missing_rtl:
        errors.append(f"matrix: RTL locales missing from spec "
                      f"{sorted(missing_rtl)}")
    if set(spec.get("rtl_locales", [])) != RTL:
        errors.append("matrix: rtl_locales field != {ar, fa, ur}")
    sizes = spec.get("sizes", [])
    if not any(s.get("width", 9999) <= 360 for s in sizes):
        errors.append("matrix: no small-phone size (width <= 360); "
                      "overflow at 320px would go unseen")
    if 2.0 not in spec.get("text_scales", []):
        errors.append("matrix: text_scales lacks 2.0 (large-text a11y)")
    cells = (len(spec.get("surfaces", [])) * len(spec.get("locales", []))
             * len(sizes) * len(spec.get("text_scales", [])))
    present = 0
    for golden in spec.get("goldens_present", []):
        if (root / golden["path"]).is_file():
            present += 1
        else:
            errors.append(f"matrix: declared golden missing on disk: "
                          f"{golden['path']}")
    return cells, present


def check_ci(root, errors, blockers):
    path = root / ".github/workflows/device-layers.yml"
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        errors.append(f"ci: workflow unreadable ({exc})")
        return
    for job in CI_JOBS:
        if not re.search(rf"^  {re.escape(job)}:", text, re.M):
            errors.append(f"ci: device-layer job {job!r} missing")
    if "check_coverage.py" not in text:
        blockers.append("ci: l10n checker not run in CI "
                        "(tools/l10n/check_coverage.py)")
    if "build_facts.py" not in text:
        blockers.append("ci: BUILD-FACTS stale-claim gate not run in CI")
    if "check_release_gate.py" not in text:
        blockers.append("ci: this release gate not run in CI yet "
                        "(snippet: tools/release_gate/README.md)")
    if "tree/tools" not in text:
        blockers.append("ci: workflow paths filter is tree/app/** only; "
                        "tools-only changes trigger no CI")


def check_locale_wiring(root, blockers):
    main = (root / "tree/app/lib/main.dart").read_text(encoding="utf-8")
    pubspec = (root / "tree/app/pubspec.yaml").read_text(encoding="utf-8")
    router = (root / "tree/app/lib/features/routing/majlis_router.dart"
              ).read_text(encoding="utf-8")
    if "flutter_localizations" not in pubspec:
        blockers.append("i18n: flutter_localizations not in pubspec; "
                        "14 ARB catalogs are not wired into the app")
    if "localizationsDelegates" not in main and "locale:" not in main:
        blockers.append("i18n: MaterialApp has no locale/delegates; "
                        "UI language cannot change from hardcoded Arabic")
    if "TextDirection.rtl" in router and "isRtl" not in router:
        blockers.append("rtl: router hardcodes TextDirection.rtl for "
                        "every screen (LTR locales would render RTL)")


def run(root):
    errors, blockers = [], []
    keys = check_arb(root, errors)
    check_rtl_catalog(root, errors)
    buttons = check_icon_buttons(root, errors)
    cells, goldens = check_matrix(root, errors)
    check_ci(root, errors, blockers)
    check_locale_wiring(root, blockers)
    facts = {"arb_keys_per_locale": keys, "icon_buttons": buttons,
             "matrix_cells": cells, "goldens_present": goldens}
    return errors, blockers, facts


def checklist(root):
    errors, blockers, facts = run(root)
    head = subprocess.run(["git", "-C", str(root), "rev-parse", "--short",
                           "HEAD"], capture_output=True, text=True)
    platforms = [p for p in ("android", "ios", "linux", "macos",
                             "windows", "web")
                 if (root / f"tree/app/{p}").is_dir()]
    lines = [
        "# Majlis release checklist (generated from measured facts)",
        f"- git HEAD: {head.stdout.strip() or 'UNKNOWN'}",
        f"- locales: {len(LAUNCH)} ARB catalogs x "
        f"{facts['arb_keys_per_locale']} keys (parity gated)",
        f"- platform folders in tree: {platforms or 'none'} "
        f"(others generated ephemerally in CI)",
        f"- screenshot matrix: {facts['goldens_present']}/"
        f"{facts['matrix_cells']} cells have goldens",
        f"- IconButtons with accessible name: {facts['icon_buttons']} "
        f"checked",
        "- [ ] flutter analyze + test green in CI (Android/web measured; "
        "iOS simulator gated weekly/manual)",
        "- [ ] devices: real Android/iOS hardware NOT TESTED "
        "(emulator/simulator only, 1/5 layers per parent context)",
        "- [ ] performance: no profile/timeline budget measured "
        "NOT TESTED",
        "- [ ] signing/notarisation, price/payout, publishing + Nour "
        "approval: Nero decisions, not done by this gate",
    ]
    lines += [f"- BLOCKER: {b}" for b in blockers]
    lines += [f"- FAIL: {e}" for e in errors]
    return "\n".join(lines)


def main(argv):
    root = Path(argv[1]) if len(argv) > 1 else Path.cwd()
    if "--checklist" in argv:
        print(checklist(root))
        return 0
    errors, blockers, facts = run(root)
    print(f"facts: {facts}")
    for blocker in blockers:
        print(f"BLOCKER: {blocker}")
    if errors:
        print(f"\nFAIL: {len(errors)} error(s)")
        for error in errors:
            print(f"  - {error}")
        return 1
    if blockers and "--strict" in argv:
        print(f"\nFAIL (strict): {len(blockers)} named blocker(s) stand")
        return 1
    print("\nPASS: hard checks green"
          + (f"; {len(blockers)} named blocker(s) above (not hidden)"
             if blockers else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
