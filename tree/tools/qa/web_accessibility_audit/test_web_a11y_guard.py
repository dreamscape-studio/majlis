#!/usr/bin/env python3
"""Tests for web_a11y_guard. The scaffold fixture is the pre-fix
tree/app/web (Flutter template) and must FAIL; the real tree/app/web
must PASS. Planted mutations prove each rule can fail."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import web_a11y_guard as guard

HERE = Path(__file__).resolve().parent
REAL_WEB = HERE.parents[2] / "app" / "web"
SCAFFOLD = HERE / "examples" / "scaffold"


class WebA11yGuardTest(unittest.TestCase):
    def mutated(self, html_edit=None, manifest_edit=None):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        html = (REAL_WEB / "index.html").read_text(encoding="utf-8")
        manifest = json.loads((REAL_WEB / "manifest.json").read_text(encoding="utf-8"))
        if html_edit:
            html = html_edit(html)
        if manifest_edit:
            manifest = manifest_edit(manifest)
        (tmp / "index.html").write_text(html, encoding="utf-8")
        (tmp / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
        return guard.check(tmp)

    def test_real_web_shell_is_clean(self):
        self.assertEqual(guard.check(REAL_WEB), [])

    def test_scaffold_fixture_fails(self):
        violations = guard.check(SCAFFOLD)
        self.assertGreaterEqual(len(violations), 8, violations)
        joined = "\n".join(violations)
        for rule in ("R-LANG", "R-DIR", "R-TITLE", "R-VIEWPORT",
                     "R-THEME", "R-SCAFFOLD"):
            self.assertIn(rule, joined)

    def test_commented_viewport_does_not_pass(self):
        v = self.mutated(html_edit=lambda h: h.replace(
            '<meta name="viewport"',
            '<!-- <meta name="viewport"').replace(
            'viewport-fit=cover">', 'viewport-fit=cover"> -->'))
        self.assertTrue(any(x.startswith("R-VIEWPORT") for x in v), v)

    def test_zoom_disabled_fails(self):
        v = self.mutated(html_edit=lambda h: h.replace(
            "initial-scale=1.0", "initial-scale=1.0, user-scalable=no"))
        self.assertTrue(any(x.startswith("R-ZOOM") for x in v), v)

    def test_wrong_theme_color_fails(self):
        v = self.mutated(manifest_edit=lambda m: {**m, "theme_color": "#0175C2"})
        self.assertTrue(any(x.startswith("R-MANIFEST-COLOR") for x in v), v)

    def test_missing_lang_fails(self):
        v = self.mutated(html_edit=lambda h: h.replace(' lang="ar"', ""))
        self.assertTrue(any(x.startswith("R-LANG") for x in v), v)

    def test_malformed_manifest_is_error_not_pass(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        (tmp / "index.html").write_text("<html></html>", encoding="utf-8")
        (tmp / "manifest.json").write_text("{broken", encoding="utf-8")
        with self.assertRaises(ValueError):
            guard.check(tmp)

    def test_contrast_gold_on_navy_aa(self):
        self.assertGreaterEqual(guard._contrast(guard.GOLD, guard.NAVY), 4.5)


if __name__ == "__main__":
    unittest.main()
