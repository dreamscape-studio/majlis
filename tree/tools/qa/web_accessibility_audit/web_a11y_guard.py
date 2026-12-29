#!/usr/bin/env python3
"""Web-shell accessibility + brand guard for Majlis (skill: web_accessibility_audit).

Standard library only, fail-closed. Checks the Flutter web shell
(tree/app/web/index.html + manifest.json) against the app's declared
identity in tree/app/lib/main.dart (title مجلس, deep navy #0A1628,
gold #D4AF37) and basic WCAG shell requirements:

- <html lang="ar" dir="rtl"> so screen readers pick Arabic + RTL
  (Arabic-first per README; pinned values change if Nero's open
  default-language decision lands differently).
- <title> and meta description name مجلس/Majlis, never Flutter scaffold text.
- Active viewport meta that does not disable zoom
  (no user-scalable=no, no maximum-scale < 2).
- theme-color meta and manifest theme/background = navy #0A1628.
- Manifest name/short_name/description/lang/dir match the app.
- Gold-on-navy contrast >= 4.5:1 (WCAG AA normal text), computed, not asserted.

Automated scan is a floor, never the verdict (skill rule): keyboard
journey, screen-reader pass and focus visibility on the built web app
remain manual NOT TESTED items in README.md.

Usage: python3 web_a11y_guard.py [web_dir]   # default ../../../../app/web
Exit: 0 clean, 1 violations, 2 unreadable/malformed input.
"""
import json
import re
import sys
from pathlib import Path

NAVY = "#0a1628"
GOLD = "#d4af37"
SCAFFOLD = ("majlis_app", "a new flutter project")


def _contrast(fg, bg):
    def lum(hexc):
        vals = [int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        vals = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
                for v in vals]
        return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]
    lo, hi = sorted((lum(fg), lum(bg)))
    return (hi + 0.05) / (lo + 0.05)


def check(web_dir):
    """Return list of violation strings; raise ValueError on malformed input."""
    web = Path(web_dir)
    try:
        html = (web / "index.html").read_text(encoding="utf-8")
        manifest = json.loads((web / "manifest.json").read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(str(exc)) from exc
    if not isinstance(manifest, dict):
        raise ValueError("manifest.json is not an object")

    v = []
    # Strip comments so a commented-out viewport/title cannot pass.
    live = re.sub(r"<!--.*?-->", "", html, flags=re.S)

    m = re.search(r"<html\b([^>]*)>", live, re.I)
    attrs = m.group(1) if m else ""
    if not re.search(r'\blang\s*=\s*"ar"', attrs):
        v.append('R-LANG: <html> lacks lang="ar" (screen reader language)')
    if not re.search(r'\bdir\s*=\s*"rtl"', attrs):
        v.append('R-DIR: <html> lacks dir="rtl" (Arabic-first shell)')

    title = re.search(r"<title>(.*?)</title>", live, re.I | re.S)
    if not title or "مجلس" not in title.group(1):
        v.append("R-TITLE: <title> does not name مجلس")

    desc = re.search(r'<meta[^>]+name="description"[^>]+content="([^"]*)"', live, re.I)
    if not desc or ("مجلس" not in desc.group(1) and "Majlis" not in desc.group(1)):
        v.append("R-DESC: meta description does not name مجلس/Majlis")

    vp = re.search(r'<meta[^>]+name="viewport"[^>]+content="([^"]*)"', live, re.I)
    if not vp:
        v.append("R-VIEWPORT: no active viewport meta")
    else:
        content = vp.group(1).lower().replace(" ", "")
        if "user-scalable=no" in content:
            v.append("R-ZOOM: viewport disables zoom (user-scalable=no)")
        ms = re.search(r"maximum-scale=([0-9.]+)", content)
        if ms and float(ms.group(1)) < 2:
            v.append("R-ZOOM: viewport maximum-scale < 2 blocks zoom")

    theme = re.search(r'<meta[^>]+name="theme-color"[^>]+content="([^"]*)"', live, re.I)
    if not theme or theme.group(1).strip().lower() != NAVY:
        v.append(f"R-THEME: theme-color meta is not navy {NAVY} (main.dart)")

    for field in ("name", "short_name"):
        if "مجلس" not in str(manifest.get(field, "")):
            v.append(f"R-MANIFEST-NAME: manifest {field} does not name مجلس")
    if "مجلس" not in str(manifest.get("description", "")) and \
            "Majlis" not in str(manifest.get("description", "")):
        v.append("R-MANIFEST-DESC: manifest description does not name مجلس/Majlis")
    for field in ("theme_color", "background_color"):
        if str(manifest.get(field, "")).strip().lower() != NAVY:
            v.append(f"R-MANIFEST-COLOR: manifest {field} is not navy {NAVY}")
    if manifest.get("lang") != "ar" or manifest.get("dir") != "rtl":
        v.append('R-MANIFEST-LANG: manifest lacks lang="ar"/dir="rtl"')
    icons = manifest.get("icons")
    if not isinstance(icons, list) or not icons or any(
            not isinstance(i, dict) or not i.get("src") or not i.get("sizes")
            for i in icons):
        v.append("R-ICONS: manifest icons missing src/sizes")

    if not re.search(r"<noscript>.+?</noscript>", live, re.I | re.S):
        v.append("R-NOSCRIPT: no <noscript> fallback message")

    blob = (live + json.dumps(manifest, ensure_ascii=False)).lower()
    for s in SCAFFOLD:
        if s in blob:
            v.append(f"R-SCAFFOLD: scaffold text remains: {s!r}")

    ratio = _contrast(GOLD, NAVY)
    if ratio < 4.5:
        v.append(f"R-CONTRAST: gold {GOLD} on navy {NAVY} is {ratio:.2f}:1 < 4.5:1")
    return v


def main(argv):
    web_dir = argv[1] if len(argv) > 1 else str(
        Path(__file__).resolve().parents[3] / "app" / "web")
    try:
        violations = check(web_dir)
    except ValueError as exc:
        print(f"ERROR: {exc}")
        return 2
    if violations:
        for item in violations:
            print(item)
        return 1
    print(f"OK: web shell clean; gold-on-navy contrast "
          f"{_contrast(GOLD, NAVY):.2f}:1 (>= 4.5:1 AA)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
