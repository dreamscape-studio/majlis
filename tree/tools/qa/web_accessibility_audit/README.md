# Web accessibility audit guard — Majlis web shell

Skill applied: `web_accessibility_audit` (automated scan first with
violation locations; manual keyboard/screen-reader pass still required —
automated is a floor, never the verdict). Also serves `brand_guidelines`:
shell identity must match `tree/app/lib/main.dart` (مجلس, navy `#0A1628`,
gold `#D4AF37`, computed contrast 8.62:1, WCAG AA).

Gap found 2026-12-28: `tree/app/web/` was untouched Flutter scaffold
(no `lang`/`dir`, `majlis_app` title, scaffold description, viewport
commented out, `#0175C2` theme, no `<noscript>`). Guard reported
15 violations on the scaffold fixture (`examples/scaffold/`, the pre-fix
files) and 0 after the fix.

Run:

```
python3 web_a11y_guard.py            # checks tree/app/web, exit 0/1/2
python3 web_a11y_guard.py examples/scaffold   # must exit 1
python3 -m unittest test_web_a11y_guard -v    # 8/8
```

Full 74-skill Majlis audit: `SKILL-AUDIT-MAJLIS-2026-12-28.md`.

NOT TESTED: manual keyboard journey, screen-reader pass, visible focus
on the built web app; real devices; default-language scope (pinned
`lang="ar"` follows Arabic-first README until Nero's open decision lands).
