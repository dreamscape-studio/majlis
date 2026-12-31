#!/usr/bin/env python3
"""Planted-bug tests for check_release_gate.py (stdlib unittest).

Each hard check must FAIL on a planted defect in a scratch copy of the
minimal tree shape, and pass on the clean shape. A gate that cannot
fail is not a gate (Rasid lesson, AGENTS.md).
Run: python3 -m unittest tree/tools/release_gate/test_release_gate.py
"""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import check_release_gate as gate

REAL = Path(__file__).resolve().parents[3]  # majlis repo root


def build_tree(dst):
    """Minimal clean tree: copy the real files the gate reads."""
    files = [
        ".github/workflows/device-layers.yml",
        "tree/app/lib/main.dart",
        "tree/app/lib/l10n/l10n_catalog.dart",
        "tree/app/lib/features/routing/majlis_router.dart",
        "tree/app/pubspec.yaml",
        "tree/tools/release_gate/screenshot_matrix.json",
        "tree/app/test/goldens/majlis_real_app_home.png",
    ]
    for rel in files:
        target = dst / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(REAL / rel, target)
    arb_dst = dst / "tree/app/lib/l10n/arb"
    shutil.copytree(REAL / "tree/app/lib/l10n/arb", arb_dst)
    lib_dst = dst / "tree/app/lib"
    for dart in (REAL / "tree/app/lib").rglob("*.dart"):
        target = lib_dst / dart.relative_to(REAL / "tree/app/lib")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(dart, target)
    return dst


class ReleaseGateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.root = build_tree(self.tmp / "repo")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def errors(self):
        return gate.run(self.root)[0]

    def test_clean_tree_passes_hard_checks(self):
        self.assertEqual(self.errors(), [])

    def test_real_tree_passes_hard_checks(self):
        self.assertEqual(gate.run(REAL)[0], [])

    def test_planted_missing_locale_fails(self):
        (self.root / "tree/app/lib/l10n/arb/app_ja.arb").unlink()
        self.assertTrue(any("app_ja" in e for e in self.errors()))

    def test_planted_key_drift_fails(self):
        path = self.root / "tree/app/lib/l10n/arb/app_de.arb"
        data = json.loads(path.read_text(encoding="utf-8"))
        data.pop(next(k for k in data if not k.startswith("@")))
        path.write_text(json.dumps(data), encoding="utf-8")
        self.assertTrue(any("de key set" in e for e in self.errors()))

    def test_planted_rtl_unmark_fails(self):
        path = self.root / "tree/app/lib/l10n/l10n_catalog.dart"
        text = path.read_text(encoding="utf-8").replace(
            "'fa', 'Persian', 'فارسی', rtl: true",
            "'fa', 'Persian', 'فارسی'")
        path.write_text(text, encoding="utf-8")
        self.assertTrue(any(e.startswith("rtl:") for e in self.errors()))

    def test_planted_iconbutton_without_tooltip_fails(self):
        path = self.root / "tree/app/lib/features/chat/chat_screen.dart"
        text = path.read_text(encoding="utf-8").replace(
            "tooltip: strings.send,", "")
        path.write_text(text, encoding="utf-8")
        self.assertTrue(any("without tooltip" in e
                            for e in self.errors()))

    def test_planted_matrix_without_rtl_fails(self):
        path = (self.root
                / "tree/tools/release_gate/screenshot_matrix.json")
        spec = json.loads(path.read_text(encoding="utf-8"))
        spec["locales"] = ["en", "de", "ja"]
        path.write_text(json.dumps(spec), encoding="utf-8")
        self.assertTrue(any("RTL locales missing" in e
                            for e in self.errors()))

    def test_planted_missing_golden_fails(self):
        (self.root
         / "tree/app/test/goldens/majlis_real_app_home.png").unlink()
        self.assertTrue(any("golden missing" in e
                            for e in self.errors()))

    def test_planted_ci_job_removed_fails(self):
        path = self.root / ".github/workflows/device-layers.yml"
        text = path.read_text(encoding="utf-8").replace(
            "  ios-simulator:", "  ios-removed:")
        path.write_text(text, encoding="utf-8")
        self.assertTrue(any("ios-simulator" in e for e in self.errors()))

    def test_blockers_named_not_hidden(self):
        _, blockers, facts = gate.run(self.root)
        joined = " ".join(blockers)
        self.assertIn("flutter_localizations", joined)
        self.assertIn("hardcodes TextDirection.rtl", joined)
        self.assertEqual(facts["matrix_cells"], 144)
        self.assertEqual(facts["goldens_present"], 1)


if __name__ == "__main__":
    unittest.main()
