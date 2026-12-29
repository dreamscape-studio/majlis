#!/usr/bin/env python3
"""Tests for integration_gate, including the negative cases the gate exists
to catch. Run from the delivery root:

    python3 -m unittest discover -s tools/integration/tests -v
"""

import errno
import json
import os
import signal
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import integration_gate as gate  # noqa: E402

PASSING_TEST = (
    "import unittest\n"
    "class T(unittest.TestCase):\n"
    "    def test_ok(self):\n"
    "        self.assertEqual(1 + 1, 2)\n"
)
FAILING_TEST = (
    "import unittest\n"
    "class T(unittest.TestCase):\n"
    "    def test_bad(self):\n"
    "        self.assertEqual(1 + 1, 3)\n"
)


def make_lane(root: Path, test_body: str | None = PASSING_TEST,
              extra: dict[str, str] | None = None,
              test_command: list[str] | None = None) -> dict:
    """Create a minimal valid lane tree under root and return its manifest."""
    pkg = root / "tools" / "demo"
    (pkg / "tests").mkdir(parents=True, exist_ok=True)
    (pkg / "demo.py").write_text("VALUE = 42\n", encoding="utf-8")
    (pkg / "README.md").write_text("# demo lane\n", encoding="utf-8")
    if test_body is not None:
        (pkg / "tests" / "test_demo.py").write_text(test_body, encoding="utf-8")
    for rel, body in (extra or {}).items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
    manifest = gate.build_manifest(
        root, lane="I-99", owner="Tester", reviewer="Reviewer",
        allowed_prefixes=["tools/demo/"], test_command=test_command)
    (root / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def rewrite_manifest(root: Path, mutate) -> None:
    path = root / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    mutate(manifest)
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


class GateTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.lane = self.base / "lane"
        self.lane.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def verify(self, source, **kw):
        kw.setdefault("staging_dir", None)
        kw.setdefault("apply_to", None)
        kw.setdefault("run_test_suite", True)
        kw.setdefault("timeout", 60)
        kw.setdefault("force_overwrite", False)
        kw.setdefault("allow_not_run_apply", False)
        return gate.verify(source, **kw)

    def check(self, report, name):
        return next(c for c in report.checks if c.name == name)


class TestHappyPath(GateTestCase):
    def test_directory_delivery_passes(self):
        make_lane(self.lane)
        report = self.verify(self.lane)
        self.assertEqual(report.overall, gate.PASS, report.as_dict())
        self.assertEqual(self.check(report, "tests").status, gate.PASS)

    def test_zip_delivery_passes_and_pack_is_deterministic(self):
        make_lane(self.lane)
        z1, z2 = self.base / "a.zip", self.base / "b.zip"
        gate.pack(self.lane, z1)
        gate.pack(self.lane, z2)
        self.assertEqual(gate.sha256_file(z1), gate.sha256_file(z2))
        report = self.verify(z1)
        self.assertEqual(report.overall, gate.PASS, report.as_dict())

    def test_apply_copies_verified_files(self):
        make_lane(self.lane)
        target = self.base / "tree"
        target.mkdir()
        report = self.verify(self.lane, apply_to=target)
        self.assertEqual(report.overall, gate.PASS, report.as_dict())
        self.assertEqual((target / "tools/demo/demo.py").read_text(), "VALUE = 42\n")
        self.assertIn("tools/demo/demo.py", report.applied)
        self.assertFalse((target / "manifest.json").exists())

    def test_manifest_test_command_is_used(self):
        make_lane(self.lane, test_command=[
            sys.executable, "-m", "unittest", "discover",
            "-s", "tools/demo/tests"])
        report = self.verify(self.lane)
        self.assertEqual(report.overall, gate.PASS, report.as_dict())
        self.assertIn("unittest", " ".join(report.test_command))


class TestNegativeVerification(GateTestCase):
    def test_hash_mismatch_fails_and_tests_not_run(self):
        make_lane(self.lane)
        (self.lane / "tools/demo/demo.py").write_text("VALUE = 0  # tampered\n")
        report = self.verify(self.lane)
        self.assertEqual(report.overall, gate.FAIL)
        self.assertEqual(self.check(report, "hashes_match").status, gate.FAIL)
        # Unverified code is never executed.
        self.assertEqual(self.check(report, "tests").status, gate.NOT_RUN)

    def test_unlisted_file_fails(self):
        make_lane(self.lane)
        (self.lane / "tools/demo/sneaky.py").write_text("import os\n")
        report = self.verify(self.lane)
        self.assertEqual(self.check(report, "hashes_match").status, gate.FAIL)
        self.assertIn("unlisted", self.check(report, "hashes_match").detail)

    def test_missing_listed_file_fails(self):
        make_lane(self.lane)
        (self.lane / "tools/demo/README.md").unlink()
        report = self.verify(self.lane)
        self.assertEqual(self.check(report, "hashes_match").status, gate.FAIL)
        self.assertIn("missing", self.check(report, "hashes_match").detail)

    def test_path_outside_allowed_prefix_fails(self):
        make_lane(self.lane)
        rewrite_manifest(self.lane, lambda m: m["files"].append(
            {"path": "app/lib/main.dart", "sha256": "0" * 64, "bytes": 1}))
        report = self.verify(self.lane)
        self.assertEqual(self.check(report, "paths_allowed").status, gate.FAIL)
        self.assertEqual(report.overall, gate.FAIL)

    def test_missing_manifest_fails(self):
        (self.lane / "tools/demo").mkdir(parents=True)
        (self.lane / "tools/demo/x.py").write_text("x = 1\n")
        report = self.verify(self.lane)
        self.assertEqual(self.check(report, "manifest").status, gate.FAIL)
        self.assertEqual(report.overall, gate.FAIL)

    def test_manifest_test_command_as_shell_string_fails(self):
        make_lane(self.lane)
        rewrite_manifest(self.lane,
                         lambda m: m.update(test_command="python3 -m unittest; rm -rf /"))
        report = self.verify(self.lane)
        self.assertEqual(self.check(report, "manifest").status, gate.FAIL)

    def test_duplicate_manifest_entry_fails(self):
        make_lane(self.lane)
        rewrite_manifest(self.lane, lambda m: m["files"].append(dict(m["files"][0])))
        report = self.verify(self.lane)
        self.assertEqual(self.check(report, "manifest").status, gate.FAIL)


class TestArchiveSafety(GateTestCase):
    def make_zip(self, entries: dict[str, bytes], name="evil.zip") -> Path:
        zpath = self.base / name
        with zipfile.ZipFile(zpath, "w") as zf:
            for arcname, data in entries.items():
                zf.writestr(arcname, data)
        return zpath

    def test_zip_slip_rejected_and_nothing_extracted(self):
        zpath = self.make_zip({"../escape.py": b"x = 1\n",
                               "manifest.json": b"{}"})
        staging = self.base / "staging"
        report = self.verify(zpath, staging_dir=staging)
        self.assertEqual(self.check(report, "archive_safety").status, gate.FAIL)
        self.assertFalse((self.base / "escape.py").exists())
        self.assertEqual(list(staging.rglob("*")), [])

    def test_absolute_path_rejected(self):
        zpath = self.make_zip({"/tmp/abs.py": b"x = 1\n"})
        report = self.verify(zpath)
        self.assertEqual(self.check(report, "archive_safety").status, gate.FAIL)

    def test_backslash_path_rejected(self):
        zpath = self.make_zip({"tools\\demo\\x.py": b"x = 1\n"})
        report = self.verify(zpath)
        self.assertEqual(self.check(report, "archive_safety").status, gate.FAIL)

    def test_duplicate_entry_rejected(self):
        zpath = self.base / "dup.zip"
        with zipfile.ZipFile(zpath, "w") as zf:
            zf.writestr("tools/demo/x.py", "x = 1\n")
            zf.writestr("tools/demo/x.py", "x = 2\n")
        report = self.verify(zpath)
        self.assertEqual(self.check(report, "archive_safety").status, gate.FAIL)
        self.assertIn("duplicate", self.check(report, "archive_safety").detail)

    def test_symlink_entry_rejected(self):
        zpath = self.base / "link.zip"
        info = zipfile.ZipInfo("tools/demo/link.py")
        info.create_system = 3
        info.external_attr = 0o120777 << 16
        with zipfile.ZipFile(zpath, "w") as zf:
            zf.writestr(info, "/etc/passwd")
        report = self.verify(zpath)
        self.assertEqual(self.check(report, "archive_safety").status, gate.FAIL)
        self.assertIn("symlink", self.check(report, "archive_safety").detail)

    def test_not_a_zip_fails(self):
        bogus = self.base / "bogus.zip"
        bogus.write_bytes(b"this is not a zip")
        report = self.verify(bogus)
        self.assertEqual(report.overall, gate.FAIL)

    def test_nonempty_staging_refused(self):
        make_lane(self.lane)
        staging = self.base / "staging"
        staging.mkdir()
        (staging / "leftover.txt").write_text("old delivery\n")
        report = self.verify(self.lane, staging_dir=staging)
        self.assertEqual(report.overall, gate.FAIL)
        self.assertIn("not empty", self.check(report, "archive_safety").detail)


class TestTestOutcomes(GateTestCase):
    def test_failing_tests_fail_gate_and_block_apply(self):
        make_lane(self.lane, test_body=FAILING_TEST)
        target = self.base / "tree"
        target.mkdir()
        report = self.verify(self.lane, apply_to=target)
        self.assertEqual(self.check(report, "tests").status, gate.FAIL)
        self.assertEqual(self.check(report, "apply").status, gate.NOT_RUN)
        self.assertEqual(report.overall, gate.FAIL)
        self.assertEqual(list(target.rglob("*")), [])

    def test_no_tests_is_not_run_never_pass(self):
        make_lane(self.lane, test_body=None)
        report = self.verify(self.lane)
        self.assertEqual(self.check(report, "tests").status, gate.NOT_RUN)
        self.assertEqual(report.overall, gate.NOT_RUN)

    def test_no_tests_blocks_apply_unless_explicitly_allowed(self):
        make_lane(self.lane, test_body=None)
        target = self.base / "tree"
        target.mkdir()
        report = self.verify(self.lane, apply_to=target)
        self.assertEqual(self.check(report, "apply").status, gate.NOT_RUN)
        self.assertEqual(list(target.rglob("*")), [])
        report = self.verify(self.lane, apply_to=target, allow_not_run_apply=True)
        self.assertEqual(self.check(report, "apply").status, gate.PASS)
        self.assertTrue((target / "tools/demo/demo.py").is_file())
        # Even after an allowed apply, the gate itself stays NOT_RUN.
        self.assertEqual(report.overall, gate.NOT_RUN)

    def test_missing_runner_is_not_run(self):
        make_lane(self.lane, test_command=["definitely-not-a-real-runner-xyz", "test"])
        report = self.verify(self.lane)
        self.assertEqual(self.check(report, "tests").status, gate.NOT_RUN)
        self.assertEqual(report.overall, gate.NOT_RUN)

    def test_no_tests_flag_is_not_run(self):
        make_lane(self.lane)
        report = self.verify(self.lane, run_test_suite=False)
        self.assertEqual(report.overall, gate.NOT_RUN)


class TestApplySafety(GateTestCase):
    def test_conflicting_destination_blocks_whole_apply(self):
        make_lane(self.lane)
        target = self.base / "tree"
        (target / "tools/demo").mkdir(parents=True)
        (target / "tools/demo/demo.py").write_text("VALUE = 'local edit'\n")
        report = self.verify(self.lane, apply_to=target)
        self.assertEqual(self.check(report, "apply").status, gate.FAIL)
        # Preflight: not even the non-conflicting files were written.
        self.assertFalse((target / "tools/demo/README.md").exists())
        self.assertEqual((target / "tools/demo/demo.py").read_text(),
                         "VALUE = 'local edit'\n")

    def test_force_overwrite_replaces_conflict(self):
        make_lane(self.lane)
        target = self.base / "tree"
        (target / "tools/demo").mkdir(parents=True)
        (target / "tools/demo/demo.py").write_text("VALUE = 'local edit'\n")
        report = self.verify(self.lane, apply_to=target, force_overwrite=True)
        self.assertEqual(report.overall, gate.PASS, report.as_dict())
        self.assertEqual((target / "tools/demo/demo.py").read_text(), "VALUE = 42\n")

    def test_identical_destination_is_not_a_conflict(self):
        make_lane(self.lane)
        target = self.base / "tree"
        (target / "tools/demo").mkdir(parents=True)
        (target / "tools/demo/demo.py").write_text("VALUE = 42\n")
        report = self.verify(self.lane, apply_to=target)
        self.assertEqual(report.overall, gate.PASS, report.as_dict())


class TestManifestGeneration(GateTestCase):
    def test_build_manifest_rejects_outside_prefix(self):
        (self.lane / "tools/demo").mkdir(parents=True)
        (self.lane / "tools/demo/x.py").write_text("x = 1\n")
        (self.lane / "stray.py").write_text("y = 2\n")
        with self.assertRaises(ValueError):
            gate.build_manifest(self.lane, "I-99", "Tester", "Reviewer",
                                ["tools/demo/"], None)

    def test_cli_exit_codes(self):
        make_lane(self.lane)
        self.assertEqual(gate.main(["verify", str(self.lane), "--no-tests"]), 2)
        self.assertEqual(gate.main(["verify", str(self.lane)]), 0)
        (self.lane / "tools/demo/demo.py").write_text("tampered\n")
        self.assertEqual(gate.main(["verify", str(self.lane)]), 1)


class TestWindowsPaths(GateTestCase):
    """Win32 rules apply on every host (slice 2): a name Linux accepts but
    Windows redirects must never stage, or the same delivery is a
    different file -- or a device -- after a Windows merge."""

    UNSAFE = {
        "C:/evil.py": "Windows-illegal",
        "C:evil.py": "Windows-illegal",          # drive-relative
        "tools/file.txt:stream": "Windows-illegal",  # alternate data stream
        "tools/a<b.py": "Windows-illegal",
        "tools/a>b.py": "Windows-illegal",
        'tools/a"b.py': "Windows-illegal",
        "tools/a|b.py": "Windows-illegal",
        "tools/a?b.py": "Windows-illegal",
        "tools/a*b.py": "Windows-illegal",
        "//server/share/x.py": "UNC",
        "tools/CON.txt": "reserved",
        "tools/con": "reserved",
        "tools/PRN.py": "reserved",
        "tools/AUX": "reserved",
        "tools/nul.txt": "reserved",
        "tools/COM1.py": "reserved",
        "tools/lpt9.txt": "reserved",
        "tools/name.": "dot or space",
        "tools/name ": "dot or space",
        "tools/dir./x.py": "dot or space",
        "tools/a/./b.py": "traversal",
        "tools//b.py": "traversal",
        "./tools/b.py": "traversal",
        "tools/" + "a" * 256: "255",
        "tools/bad\x01name.py": "control",
    }
    SAFE = [
        "tools/integration/integration_gate.py",
        "tools/console.py",       # reserved stem must match exactly
        "tools/com10.py",
        "tools/auxiliary.txt",
        "tools/my file.txt",      # inner space is fine; trailing is not
        "tools/.hidden",
        "tools/.gitignore",
        "app/lib/l10n/arb/app_ar.arb",
        "tools/naïve-ünïcode.py",
    ]

    def test_unsafe_windows_names_rejected_with_reason(self):
        for name, fragment in self.UNSAFE.items():
            with self.subTest(name=name):
                reason = gate.unsafe_path_reason(name)
                self.assertIsNotNone(reason)
                self.assertIn(fragment, reason)

    def test_safe_names_still_accepted(self):
        for name in self.SAFE:
            with self.subTest(name=name):
                self.assertIsNone(gate.unsafe_path_reason(name))

    def test_windows_names_in_zip_rejected_before_extraction(self):
        for entry in ("C:/evil.py", "tools/CON.txt",
                      "tools/file.txt:ads", "tools/name."):
            with self.subTest(entry=entry):
                zpath = self.base / "win.zip"
                with zipfile.ZipFile(zpath, "w") as zf:
                    zf.writestr(entry, "x = 1\n")
                    zf.writestr("manifest.json", "{}")
                staging = self.base / "staging"
                report = self.verify(zpath, staging_dir=staging)
                self.assertEqual(
                    self.check(report, "archive_safety").status, gate.FAIL)
                self.assertEqual(list(staging.rglob("*")), [])
                zpath.unlink()


def write_files(root: Path, files: dict[str, str]) -> None:
    for rel, body in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")


class TestDiscoveryBranches(GateTestCase):
    """cargo / npm / flutter discovery (slice 2): shallowest real package,
    generated trees ignored, offline argv, flutter cwd = its package."""

    def plan(self, files):
        write_files(self.lane, files)
        return gate.discover_test_plan(self.lane, {})

    def test_cargo_shallowest_and_offline(self):
        plan = self.plan({
            "core-rust/Cargo.toml": "[package]\n",
            "core-rust/member/Cargo.toml": "[package]\n",
            "core-rust/target/debug/Cargo.toml": "[package]\n",
        })
        self.assertEqual(plan, (["cargo", "test", "--offline",
                                 "--manifest-path", "core-rust/Cargo.toml"],
                                "."))

    def test_cargo_only_in_target_is_not_a_package(self):
        self.assertIsNone(self.plan({"x/target/Cargo.toml": "[package]\n"}))

    def test_npm_nested_prefix_and_offline(self):
        plan = self.plan({
            "relay/package.json": json.dumps(
                {"scripts": {"test": "node --test"}}),
            "relay/node_modules/dep/package.json": json.dumps(
                {"scripts": {"test": "evil"}}),
        })
        self.assertEqual(plan, (["npm", "--offline", "test",
                                 "--prefix", "relay"], "."))

    def test_npm_root_prefix_is_dot(self):
        plan = self.plan({"package.json": json.dumps(
            {"scripts": {"test": "node --test"}})})
        self.assertEqual(plan[0][-1], ".")

    def test_npm_unusable_package_json_skipped_not_fatal(self):
        # Broken JSON, a JSON list, non-dict scripts, empty test and the
        # npm-init placeholder all mean "no suite here"; a later valid
        # package still wins instead of the gate crashing or FAILing.
        plan = self.plan({
            "a/package.json": "{not json",
            "b/package.json": json.dumps(["not", "a", "dict"]),
            "c/package.json": json.dumps({"scripts": "nope"}),
            "d/package.json": json.dumps({"scripts": {"test": "  "}}),
            "e/package.json": json.dumps({"scripts": {"test":
                'echo "Error: no test specified" && exit 1'}}),
            "f/package.json": json.dumps({"scripts": {"test": "node --test"}}),
        })
        self.assertEqual(plan[0][-1], "f")

    def test_npm_placeholder_only_is_not_run(self):
        self.assertIsNone(self.plan({"package.json": json.dumps(
            {"scripts": {"test":
             'echo "Error: no test specified" && exit 1'}})}))

    def test_flutter_nested_package_runs_in_its_directory(self):
        plan = self.plan({
            "app/pubspec.yaml": "name: app\ndependencies:\n  flutter:\n"
                                "    sdk: flutter\n",
            "app/test/widget_test.dart": "void main() {}\n",
            "app/build/unit_test_assets/pubspec.yaml": "flutter: x\n",
        })
        self.assertEqual(plan, (["flutter", "test", "--no-pub"], "app"))

    def test_flutter_integration_test_only(self):
        plan = self.plan({
            "pubspec.yaml": "name: app\nflutter:\n  uses-material: true\n",
            "integration_test/app_test.dart": "void main() {}\n",
        })
        self.assertEqual(plan, (["flutter", "test", "--no-pub",
                                 "integration_test"], "."))

    def test_flutter_without_tests_or_pure_dart_is_not_run(self):
        self.assertIsNone(self.plan({
            "app/pubspec.yaml": "name: app\nflutter: {}\n",
            "app/lib/main.dart": "void main() {}\n",
        }))
        write_files(self.lane, {
            "tool/pubspec.yaml": "name: tool\ndependencies:\n  args: any\n",
            "tool/test/tool_test.dart": "void main() {}\n",
        })
        self.assertIsNone(gate.discover_test_plan(self.lane, {}))

    def test_discovery_priority_python_then_cargo_then_npm_then_flutter(self):
        files = {
            "app/pubspec.yaml": "flutter: {}\n",
            "app/test/a_test.dart": "void main() {}\n",
            "relay/package.json": json.dumps({"scripts": {"test": "x"}}),
            "core/Cargo.toml": "[package]\n",
        }
        self.assertEqual(self.plan(files)[0][0], "cargo")
        write_files(self.lane, {"tools/demo/tests/test_demo.py": PASSING_TEST})
        self.assertIn("unittest",
                      " ".join(gate.discover_test_plan(self.lane, {})[0]))
        (self.lane / "tools/demo/tests/test_demo.py").unlink()
        (self.lane / "core/Cargo.toml").unlink()
        self.assertEqual(gate.discover_test_plan(self.lane, {})[0][0], "npm")


class TestRunnerResolution(GateTestCase):
    """Windows .cmd/.bat shims (npm, flutter) cannot be started by
    CreateProcess; they route through cmd.exe with quoted argv, and argv
    cmd.exe would reinterpret is refused. Pure-function tests: the real
    Windows behaviour stays NOT_TESTED (see README)."""

    def test_posix_resolves_via_which(self):
        resolved = gate.resolve_runner(
            ["cargo", "test"], platform="linux",
            which=lambda exe: "/usr/bin/cargo")
        self.assertEqual(resolved, ["/usr/bin/cargo", "test"])

    def test_missing_runner_is_none(self):
        self.assertIsNone(gate.resolve_runner(
            ["cargo", "test"], platform="linux", which=lambda exe: None))

    def test_windows_cmd_shim_routes_through_comspec_quoted(self):
        resolved = gate.resolve_runner(
            ["npm", "--offline", "test", "--prefix", "my relay"],
            platform="win32",
            which=lambda exe: r"C:\nodejs\npm.cmd",
            comspec=r"C:\Windows\System32\cmd.exe")
        self.assertEqual(resolved[:4], [r"C:\Windows\System32\cmd.exe",
                                        "/d", "/s", "/c"])
        self.assertIn("npm.cmd", resolved[4])
        self.assertIn('"my relay"', resolved[4])

    def test_windows_exe_runs_directly_and_ps1_is_refused(self):
        self.assertEqual(
            gate.resolve_runner(["cargo", "test"], platform="win32",
                                which=lambda exe: r"C:\cargo\cargo.exe"),
            [r"C:\cargo\cargo.exe", "test"])
        self.assertIsNone(gate.resolve_runner(
            ["flutter", "test"], platform="win32",
            which=lambda exe: r"C:\flutter\flutter.ps1"))

    def test_windows_cmd_shim_refuses_reinterpreted_argv(self):
        for bad in ("%PATH%", 'a"b', "a\nb"):
            with self.subTest(bad=bad):
                self.assertIsNone(gate.resolve_runner(
                    ["npm", "test", bad], platform="win32",
                    which=lambda exe: r"C:\nodejs\npm.cmd"))


@unittest.skipUnless(os.name == "posix",
                     "fake runner scripts are POSIX shell scripts")
class TestDiscoveryEndToEndWithFakeRunners(GateTestCase):
    """Each discovery branch actually executed end-to-end against a fake
    runner on PATH that records argv + cwd. This measures the gate's
    wiring, NOT the real cargo/npm/flutter toolchains (NOT_TESTED)."""

    def fake_runner(self, name: str) -> Path:
        bin_dir = self.base / "bin"
        bin_dir.mkdir(exist_ok=True)
        record = self.base / f"{name}.record"
        script = bin_dir / name
        script.write_text(
            "#!/bin/sh\n"
            f"printf '%s|%s\\n' \"$PWD\" \"$*\" > {record}\n"
            "exit 0\n", encoding="utf-8")
        script.chmod(0o755)
        return record

    def verify_with_fake(self, name, files, allowed):
        record = self.fake_runner(name)
        write_files(self.lane, files)
        manifest = gate.build_manifest(
            self.lane, lane="I-99", owner="Tester", reviewer="Reviewer",
            allowed_prefixes=allowed, test_command=None)
        (self.lane / "manifest.json").write_text(
            json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        path = str(self.base / "bin") + os.pathsep + os.environ["PATH"]
        with mock.patch.dict(os.environ, {"PATH": path}):
            report = self.verify(self.lane)
        self.assertEqual(report.overall, gate.PASS, report.as_dict())
        return record.read_text(encoding="utf-8").strip()

    def test_cargo_branch_executes_offline_with_manifest_path(self):
        recorded = self.verify_with_fake(
            "cargo", {"core-rust/Cargo.toml": "[package]\n"},
            ["core-rust/"])
        self.assertIn("|test --offline --manifest-path core-rust/Cargo.toml",
                      recorded)

    def test_npm_branch_executes_offline_with_prefix(self):
        recorded = self.verify_with_fake(
            "npm", {"relay/package.json": json.dumps(
                {"scripts": {"test": "node --test"}})}, ["relay/"])
        self.assertIn("|--offline test --prefix relay", recorded)

    def test_flutter_branch_executes_no_pub_in_package_dir(self):
        recorded = self.verify_with_fake(
            "flutter",
            {"app/pubspec.yaml": "name: app\nflutter: {}\n",
             "app/test/a_test.dart": "void main() {}\n"},
            ["app/"])
        cwd, _, argv = recorded.partition("|")
        self.assertTrue(cwd.endswith("/app"), recorded)
        self.assertEqual(argv, "test --no-pub")




class TestMultiLaneApply(GateTestCase):
    """Slice 3: several deliveries gated first, applied in declared
    order, path conflicts detected before writing, full rollback."""

    def lane_dir(self, dirname, files, lane_id, with_tests=True):
        root = self.base / dirname
        root.mkdir(parents=True)
        for rel, body in files.items():
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body, encoding="utf-8")
        if with_tests:
            test_rel = f"tools/{dirname}/tests/test_{dirname}.py"
            path = root / test_rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(PASSING_TEST, encoding="utf-8")
        manifest = gate.build_manifest(
            root, lane=lane_id, owner="Tester", reviewer="Reviewer",
            allowed_prefixes=["tools/"], test_command=None)
        (root / "manifest.json").write_text(
            json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        return root

    def verify_multi(self, sources, **kw):
        kw.setdefault("timeout", 60)
        return gate.verify_multi(sources, **kw)

    def multi_check(self, report, name):
        return next(c for c in report.checks if c.name == name)

    def tree_files(self, target):
        return sorted(str(p.relative_to(target))
                      for p in target.rglob("*") if p.is_file())

    def test_applies_in_declared_order_and_dedupes_identical(self):
        a = self.lane_dir("aaa", {
            "tools/aaa/a.py": "A = 1\n",
            "tools/shared/s.py": "S = 1\n",
        }, "I-A")
        b = self.lane_dir("bbb", {
            "tools/bbb/b.py": "B = 1\n",
            "tools/shared/s.py": "S = 1\n",
        }, "I-B")
        target = self.base / "tree"
        target.mkdir()
        report = self.verify_multi([a, b], apply_to=target)
        self.assertEqual(report.overall, gate.PASS, report.as_dict())
        self.assertEqual(self.multi_check(report, "path_conflicts").status,
                         gate.PASS)
        self.assertEqual(self.multi_check(report, "apply").status, gate.PASS)
        # Declared order: all of A (sorted) before B's new files; the
        # identical shared path is applied exactly once.
        self.assertEqual(report.applied, [
            "tools/aaa/a.py",
            "tools/aaa/tests/test_aaa.py",
            "tools/shared/s.py",
            "tools/bbb/b.py",
            "tools/bbb/tests/test_bbb.py",
        ])
        self.assertEqual((target / "tools/shared/s.py").read_text(), "S = 1\n")
        self.assertFalse(report.rolled_back)

    def test_same_path_different_content_blocks_before_any_write(self):
        a = self.lane_dir("aaa", {
            "tools/aaa/a.py": "A = 1\n",
            "tools/shared/s.py": "S = 1\n",
        }, "I-A")
        b = self.lane_dir("bbb", {
            "tools/bbb/b.py": "B = 1\n",
            "tools/shared/s.py": "S = 2\n",
        }, "I-B")
        target = self.base / "tree"
        target.mkdir()
        report = self.verify_multi([a, b], apply_to=target)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertEqual(self.multi_check(report, "path_conflicts").status,
                         gate.FAIL)
        self.assertIn("tools/shared/s.py",
                      self.multi_check(report, "path_conflicts").detail)
        self.assertEqual(self.multi_check(report, "apply").status,
                         gate.NOT_RUN)
        self.assertEqual(self.tree_files(target), [])

    def test_case_only_collision_blocks_before_any_write(self):
        a = self.lane_dir("aaa", {"tools/aaa/Readme.md": "one\n"}, "I-A")
        b = self.lane_dir("bbb", {"tools/aaa/README.md": "two\n"}, "I-B")
        target = self.base / "tree"
        target.mkdir()
        report = self.verify_multi([a, b], apply_to=target)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertIn("differ only in case",
                      self.multi_check(report, "path_conflicts").detail)
        self.assertEqual(self.tree_files(target), [])

    def test_file_vs_directory_conflict_blocks_before_any_write(self):
        a = self.lane_dir("aaa", {"tools/aaa/thing": "file\n"}, "I-A")
        b = self.lane_dir("bbb", {"tools/aaa/thing/inner.py": "X = 1\n"},
                          "I-B")
        target = self.base / "tree"
        target.mkdir()
        report = self.verify_multi([a, b], apply_to=target)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertIn("as a directory",
                      self.multi_check(report, "path_conflicts").detail)
        self.assertEqual(self.tree_files(target), [])

    def test_failing_lane_blocks_whole_apply(self):
        a = self.lane_dir("aaa", {"tools/aaa/a.py": "A = 1\n"}, "I-A")
        b = self.lane_dir("bbb", {"tools/bbb/b.py": "B = 1\n"}, "I-B",
                          with_tests=False)
        (b / "tools/bbb/tests").mkdir(parents=True)
        (b / "tools/bbb/tests/test_bbb.py").write_text(FAILING_TEST)
        manifest = gate.build_manifest(
            b, lane="I-B", owner="Tester", reviewer="Reviewer",
            allowed_prefixes=["tools/"], test_command=None)
        (b / "manifest.json").write_text(
            json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        target = self.base / "tree"
        target.mkdir()
        report = self.verify_multi([a, b], apply_to=target)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertEqual(self.multi_check(report, "apply").status,
                         gate.NOT_RUN)
        # Not even the passing first lane was written.
        self.assertEqual(self.tree_files(target), [])

    def test_rollback_restores_overwritten_and_removes_new(self):
        a = self.lane_dir("aaa", {"tools/aaa/a.py": "A = new\n"}, "I-A")
        b = self.lane_dir("bbb", {"tools/bbb/b.py": "B = 1\n"}, "I-B")
        target = self.base / "tree"
        (target / "tools/aaa").mkdir(parents=True)
        (target / "tools/aaa/a.py").write_text("A = old\n")
        (target / "keep.txt").write_text("keep\n")

        def fail_on_third(rel, index):
            if index == 2:
                raise RuntimeError(f"injected failure at {rel}")

        report = self.verify_multi([a, b], apply_to=target,
                                   force_overwrite=True,
                                   write_hook=fail_on_third)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertTrue(report.rolled_back)
        self.assertEqual(report.applied, [])
        self.assertIn("rolled back",
                      self.multi_check(report, "apply").detail)
        # Overwritten file restored byte-for-byte, new files and the
        # directories created for them gone, unrelated file untouched.
        self.assertEqual((target / "tools/aaa/a.py").read_text(), "A = old\n")
        self.assertEqual(self.tree_files(target),
                         ["keep.txt", "tools/aaa/a.py"])
        self.assertFalse((target / "tools/bbb").exists())

    def test_destination_conflict_preflight_blocks_multi(self):
        a = self.lane_dir("aaa", {"tools/aaa/a.py": "A = new\n"}, "I-A")
        b = self.lane_dir("bbb", {"tools/bbb/b.py": "B = 1\n"}, "I-B")
        target = self.base / "tree"
        (target / "tools/aaa").mkdir(parents=True)
        (target / "tools/aaa/a.py").write_text("A = old\n")
        report = self.verify_multi([a, b], apply_to=target)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertEqual(self.multi_check(report, "apply").status, gate.FAIL)
        self.assertEqual(self.tree_files(target), ["tools/aaa/a.py"])
        self.assertEqual((target / "tools/aaa/a.py").read_text(), "A = old\n")

    def test_not_run_lane_blocks_unless_explicitly_allowed(self):
        a = self.lane_dir("aaa", {"tools/aaa/a.py": "A = 1\n"}, "I-A")
        b = self.lane_dir("bbb", {"tools/bbb/b.py": "B = 1\n"}, "I-B",
                          with_tests=False)
        target = self.base / "tree"
        target.mkdir()
        report = self.verify_multi([a, b], apply_to=target)
        self.assertEqual(report.overall, gate.NOT_RUN, report.as_dict())
        self.assertEqual(self.multi_check(report, "apply").status,
                         gate.NOT_RUN)
        self.assertEqual(self.tree_files(target), [])
        report = self.verify_multi([a, b], apply_to=target,
                                   allow_not_run_apply=True)
        self.assertEqual(self.multi_check(report, "apply").status, gate.PASS)
        # Even after an allowed apply, the gate itself stays NOT_RUN.
        self.assertEqual(report.overall, gate.NOT_RUN)
        self.assertTrue((target / "tools/bbb/b.py").is_file())

    def test_cli_verify_multi_applies_in_order(self):
        a = self.lane_dir("aaa", {"tools/aaa/a.py": "A = 1\n"}, "I-A")
        b = self.lane_dir("bbb", {"tools/bbb/b.py": "B = 1\n"}, "I-B")
        target = self.base / "tree"
        target.mkdir()
        report_path = self.base / "multi-report.json"
        code = gate.main(["verify-multi", str(a), str(b),
                          "--apply-to", str(target),
                          "--report", str(report_path)])
        self.assertEqual(code, 0)
        self.assertTrue((target / "tools/aaa/a.py").is_file())
        self.assertTrue((target / "tools/bbb/b.py").is_file())
        data = json.loads(report_path.read_text(encoding="utf-8"))
        self.assertEqual(data["mode"], "verify-multi")
        self.assertEqual(data["overall"], gate.PASS)
        self.assertFalse(data["rolled_back"])


class TestDurableJournalRecovery(GateTestCase):
    """Slice 4: durable recovery journal before apply (recover after a
    process kill), concurrent-modification detection before each
    write, and backup disk-full fail-safe. Lane files in apply order:
    tools/demo/README.md, tools/demo/demo.py,
    tools/demo/tests/test_demo.py."""

    def make_target(self, files=None):
        target = self.base / "tree"
        target.mkdir(parents=True, exist_ok=True)
        for rel, body in (files or {}).items():
            path = target / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body, encoding="utf-8")
        return target

    def old_target(self):
        return self.make_target({
            "tools/demo/README.md": "# old readme\n",
            "tools/demo/demo.py": "VALUE = old\n",
            "keep.txt": "keep\n",
        })

    def journal_root(self, target):
        return target / gate.JOURNAL_DIR_NAME

    def apply_lane(self, target, **kw):
        kw.setdefault("force_overwrite", True)
        return self.verify(self.lane, apply_to=target, **kw)

    def craft_journal(self, target, state, entries):
        tx = self.journal_root(target) / "craftedtx"
        tx.mkdir(parents=True)
        (tx / "journal.json").write_text(json.dumps({
            "version": 1, "txid": "craftedtx", "state": state,
            "target_created": False, "created_dirs": [], "applied": [],
            "entries": entries,
        }), encoding="utf-8")
        return tx

    @unittest.skipUnless(os.name == "posix", "SIGKILL is POSIX-only")
    def test_sigkill_mid_apply_then_recover_restores_tree(self):
        make_lane(self.lane)
        target = self.old_target()
        gate_dir = Path(gate.__file__).resolve().parent
        script = (
            "import os, signal, sys\n"
            f"sys.path.insert(0, {str(gate_dir)!r})\n"
            "from pathlib import Path\n"
            "import integration_gate as gate\n"
            "def hook(rel, index):\n"
            "    if index == 1:\n"
            "        os.kill(os.getpid(), signal.SIGKILL)\n"
            f"gate.verify(Path({str(self.lane)!r}), None, "
            f"Path({str(target)!r}), True, 60, True, False, "
            "write_hook=hook)\n"
        )
        proc = subprocess.run([sys.executable, "-c", script],
                              capture_output=True, text=True, timeout=120)
        self.assertEqual(proc.returncode, -signal.SIGKILL,
                         proc.stdout + proc.stderr)
        # Partial apply is really there, and so is the durable journal.
        self.assertEqual((target / "tools/demo/README.md").read_text(),
                         "# demo lane\n")
        self.assertEqual((target / "tools/demo/demo.py").read_text(),
                         "VALUE = old\n")
        self.assertFalse(
            (target / "tools/demo/tests/test_demo.py").exists())
        tx_dirs = list(self.journal_root(target).iterdir())
        self.assertEqual(len(tx_dirs), 1)
        journal = json.loads(
            (tx_dirs[0] / "journal.json").read_text(encoding="utf-8"))
        self.assertEqual(journal["state"], "applying")
        self.assertEqual(journal["applied"], ["tools/demo/README.md"])
        # A pending journal blocks any new apply, writing nothing.
        blocked = self.apply_lane(target)
        self.assertEqual(blocked.overall, gate.FAIL, blocked.as_dict())
        self.assertIn("pending recovery journal",
                      self.check(blocked, "apply").detail)
        self.assertEqual((target / "tools/demo/README.md").read_text(),
                         "# demo lane\n")
        # Recover rolls the partial apply back exactly.
        recovery = gate.recover(target)
        self.assertEqual(recovery.overall, gate.PASS, recovery.as_dict())
        self.assertIn("tools/demo/README.md", recovery.applied)
        self.assertEqual((target / "tools/demo/README.md").read_text(),
                         "# old readme\n")
        self.assertEqual((target / "tools/demo/demo.py").read_text(),
                         "VALUE = old\n")
        self.assertEqual((target / "keep.txt").read_text(), "keep\n")
        self.assertFalse(
            (target / "tools/demo/tests/test_demo.py").exists())
        self.assertFalse(self.journal_root(target).exists())
        # And the apply can now run cleanly, journal removed on commit.
        report = self.apply_lane(target)
        self.assertEqual(report.overall, gate.PASS, report.as_dict())
        self.assertEqual((target / "tools/demo/demo.py").read_text(),
                         "VALUE = 42\n")
        self.assertFalse(self.journal_root(target).exists())

    def test_corrupt_journal_fails_and_is_kept(self):
        target = self.make_target({"keep.txt": "keep\n"})
        tx = self.journal_root(target) / "brokentx"
        tx.mkdir(parents=True)
        (tx / "journal.json").write_text("{not json", encoding="utf-8")
        recovery = gate.recover(target)
        self.assertEqual(recovery.overall, gate.FAIL, recovery.as_dict())
        self.assertIn("corrupt", self.check(recovery, "recovery").detail)
        self.assertTrue((tx / "journal.json").is_file())
        self.assertIsNotNone(recovery.journal_kept)
        self.assertEqual((target / "keep.txt").read_text(), "keep\n")

    def test_preparing_and_committed_journals_are_cleaned(self):
        for state, body in (("preparing", "old\n"),
                            ("committed", "new\n")):
            with self.subTest(state=state):
                target = self.base / f"tree-{state}"
                target.mkdir()
                (target / "a.txt").write_text(body, encoding="utf-8")
                self.craft_journal(target, state, [])
                recovery = gate.recover(target)
                self.assertEqual(recovery.overall, gate.PASS,
                                 recovery.as_dict())
                self.assertEqual((target / "a.txt").read_text(), body)
                self.assertFalse(self.journal_root(target).exists())

    def test_recovery_conflict_preserves_concurrent_content(self):
        target = self.make_target(
            {"tools/demo/new.py": "concurrent\n"})
        entry = {
            "path": "tools/demo/new.py", "existed": False,
            "pre_sha256": None, "pre_bytes": None,
            "new_sha256": gate.sha256_bytes(b"applied\n"),
            "new_bytes": len(b"applied\n"),
        }
        tx = self.craft_journal(target, "applying", [entry])
        recovery = gate.recover(target)
        self.assertEqual(recovery.overall, gate.FAIL, recovery.as_dict())
        self.assertIn("left untouched",
                      self.check(recovery, "recovery").detail)
        self.assertEqual(
            (target / "tools/demo/new.py").read_text(), "concurrent\n")
        self.assertTrue((tx / "journal.json").is_file())

    def test_cli_recover_without_journal_is_not_run(self):
        target = self.make_target({"keep.txt": "keep\n"})
        self.assertEqual(gate.main(["recover", str(target)]), 2)

    def test_free_space_preflight_blocks_before_any_write(self):
        make_lane(self.lane)
        target = self.old_target()
        with mock.patch.object(gate.shutil, "disk_usage",
                               return_value=mock.Mock(free=1)):
            report = self.apply_lane(target)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        detail = self.check(report, "apply").detail
        self.assertIn("insufficient free space", detail)
        self.assertIn("nothing written", detail)
        self.assertEqual((target / "tools/demo/README.md").read_text(),
                         "# old readme\n")
        self.assertFalse(
            (target / "tools/demo/tests/test_demo.py").exists())
        self.assertFalse(self.journal_root(target).exists())

    def test_backup_snapshot_disk_full_aborts_before_any_write(self):
        make_lane(self.lane)
        target = self.old_target()
        enospc = OSError(errno.ENOSPC, "No space left on device")
        with mock.patch.object(gate, "_snapshot_file",
                               side_effect=enospc):
            report = self.apply_lane(target)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        detail = self.check(report, "apply").detail
        self.assertIn("disk full while writing backup journal", detail)
        self.assertIn("nothing written", detail)
        self.assertEqual((target / "tools/demo/README.md").read_text(),
                         "# old readme\n")
        self.assertEqual((target / "tools/demo/demo.py").read_text(),
                         "VALUE = old\n")
        self.assertFalse(self.journal_root(target).exists())

    def test_disk_full_mid_apply_rolls_back(self):
        make_lane(self.lane)
        target = self.old_target()
        real_write = gate._write_atomic
        demo_dest = target / "tools/demo/demo.py"

        def flaky(src, dest):
            if dest == demo_dest:
                raise OSError(errno.ENOSPC, "No space left on device")
            return real_write(src, dest)

        with mock.patch.object(gate, "_write_atomic", side_effect=flaky):
            report = self.apply_lane(target)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        detail = self.check(report, "apply").detail
        self.assertIn("disk full during apply", detail)
        self.assertIn("rolled back", detail)
        self.assertEqual((target / "tools/demo/README.md").read_text(),
                         "# old readme\n")
        self.assertEqual((target / "tools/demo/demo.py").read_text(),
                         "VALUE = old\n")
        self.assertFalse(
            (target / "tools/demo/tests/test_demo.py").exists())
        self.assertFalse(self.journal_root(target).exists())

    def test_concurrent_change_to_later_file_aborts_and_rolls_back(self):
        make_lane(self.lane)
        target = self.old_target()

        def hook(rel, index):
            if index == 0:
                (target / "tools/demo/demo.py").write_text(
                    "VALUE = concurrent\n", encoding="utf-8")

        report = self.apply_lane(target, write_hook=hook)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        detail = self.check(report, "apply").detail
        self.assertIn("concurrent modification", detail)
        self.assertIn("tools/demo/demo.py", detail)
        # Earlier write rolled back; concurrent content preserved.
        self.assertEqual((target / "tools/demo/README.md").read_text(),
                         "# old readme\n")
        self.assertEqual((target / "tools/demo/demo.py").read_text(),
                         "VALUE = concurrent\n")
        self.assertFalse(self.journal_root(target).exists())

    def test_concurrent_new_file_appearing_is_not_overwritten(self):
        make_lane(self.lane)
        target = self.old_target()
        appeared = target / "tools/demo/tests/test_demo.py"

        def hook(rel, index):
            if index == 0:
                appeared.parent.mkdir(parents=True, exist_ok=True)
                appeared.write_text("concurrent test\n",
                                    encoding="utf-8")

        report = self.apply_lane(target, write_hook=hook)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertIn("concurrent modification",
                      self.check(report, "apply").detail)
        self.assertEqual(appeared.read_text(), "concurrent test\n")
        self.assertEqual((target / "tools/demo/README.md").read_text(),
                         "# old readme\n")
        self.assertEqual((target / "tools/demo/demo.py").read_text(),
                         "VALUE = old\n")
        self.assertFalse(self.journal_root(target).exists())

    def test_concurrent_ancestor_replaced_by_file_aborts(self):
        make_lane(self.lane)
        target = self.old_target()
        ancestor = target / "tools/demo/tests"

        def hook(rel, index):
            if index == 0:
                ancestor.write_text("concurrent file\n",
                                    encoding="utf-8")

        report = self.apply_lane(target, write_hook=hook)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertIn("ancestor", self.check(report, "apply").detail)
        self.assertEqual(ancestor.read_text(), "concurrent file\n")
        self.assertEqual((target / "tools/demo/README.md").read_text(),
                         "# old readme\n")
        self.assertEqual((target / "tools/demo/demo.py").read_text(),
                         "VALUE = old\n")
        self.assertFalse(self.journal_root(target).exists())

    def test_concurrent_change_during_backup_aborts_before_writes(self):
        make_lane(self.lane)
        target = self.old_target()
        real_snapshot = gate._snapshot_file
        mutated = []

        def snapshot_then_mutate(src, dest):
            real_snapshot(src, dest)
            if not mutated:
                mutated.append(True)
                (target / "tools/demo/demo.py").write_text(
                    "VALUE = concurrent\n", encoding="utf-8")

        with mock.patch.object(gate, "_snapshot_file",
                               side_effect=snapshot_then_mutate):
            report = self.apply_lane(target)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        detail = self.check(report, "apply").detail
        self.assertIn("concurrent modification", detail)
        self.assertIn("nothing written", detail)
        self.assertEqual((target / "tools/demo/README.md").read_text(),
                         "# old readme\n")
        self.assertEqual((target / "tools/demo/demo.py").read_text(),
                         "VALUE = concurrent\n")
        self.assertFalse(self.journal_root(target).exists())



class TestTreeManifestSync(GateTestCase):
    """Slice 5: deterministic tree-manifest sync + drift check."""

    def make_tree(self):
        tree = self.base / "tree"
        (tree / "tools/demo").mkdir(parents=True)
        (tree / "tools/demo/demo.py").write_text("VALUE = 42\n")
        (tree / "README.md").write_text("# tree\n")
        return tree

    def test_sync_creates_deterministic_manifest_and_is_idempotent(self):
        tree = self.make_tree()
        (tree / "__pycache__").mkdir()
        (tree / "__pycache__/x.pyc").write_bytes(b"\x00\x01")
        (tree / gate.JOURNAL_DIR_NAME).mkdir()
        report = gate.sync_tree_manifest(tree)
        self.assertEqual(report.overall, gate.PASS, report.as_dict())
        manifest_path = tree / gate.TREE_MANIFEST_NAME
        data = json.loads(manifest_path.read_text())
        self.assertEqual([f["path"] for f in data["files"]],
                         ["README.md", "tools/demo/demo.py"])
        self.assertEqual(data["file_count"], 2)
        for entry in data["files"]:
            path = tree / entry["path"]
            self.assertEqual(entry["sha256"], gate.sha256_file(path))
            self.assertEqual(entry["bytes"], path.stat().st_size)
        before = manifest_path.read_bytes()
        mtime = manifest_path.stat().st_mtime_ns
        again = gate.sync_tree_manifest(tree)
        self.assertEqual(again.overall, gate.PASS, again.as_dict())
        self.assertIn("already in sync",
                      self.check(again, "tree_manifest").detail)
        self.assertEqual(manifest_path.read_bytes(), before)
        self.assertEqual(manifest_path.stat().st_mtime_ns, mtime)
        check = gate.sync_tree_manifest(tree, check_only=True)
        self.assertEqual(check.overall, gate.PASS, check.as_dict())

    def test_check_reports_added_removed_changed_and_never_writes(self):
        tree = self.make_tree()
        gate.sync_tree_manifest(tree)
        manifest_before = (tree / gate.TREE_MANIFEST_NAME).read_bytes()
        (tree / "new.py").write_text("NEW = 1\n")
        (tree / "README.md").unlink()
        (tree / "tools/demo/demo.py").write_text("VALUE = 0\n")
        report = gate.sync_tree_manifest(tree, check_only=True)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertEqual(report.drift["added"], ["new.py"])
        self.assertEqual(report.drift["removed"], ["README.md"])
        self.assertEqual(report.drift["changed"], ["tools/demo/demo.py"])
        detail = self.check(report, "tree_manifest").detail
        for name in ("new.py", "README.md", "tools/demo/demo.py"):
            self.assertIn(name, detail)
        self.assertEqual((tree / gate.TREE_MANIFEST_NAME).read_bytes(),
                         manifest_before)
        # Sync absorbs the drift; check then passes.
        synced = gate.sync_tree_manifest(tree)
        self.assertEqual(synced.overall, gate.PASS, synced.as_dict())
        self.assertIn("drift absorbed",
                      self.check(synced, "tree_manifest").detail)
        self.assertEqual(
            gate.sync_tree_manifest(tree, check_only=True).overall,
            gate.PASS)

    def test_check_missing_manifest_is_not_run_and_cli_exit_codes(self):
        tree = self.make_tree()
        report = gate.sync_tree_manifest(tree, check_only=True)
        self.assertEqual(report.overall, gate.NOT_RUN, report.as_dict())
        self.assertFalse((tree / gate.TREE_MANIFEST_NAME).exists())
        self.assertEqual(
            gate.main(["sync-tree-manifest", str(tree), "--check"]), 2)
        self.assertEqual(gate.main(["sync-tree-manifest", str(tree)]), 0)
        self.assertEqual(
            gate.main(["sync-tree-manifest", str(tree), "--check"]), 0)
        (tree / "README.md").write_text("# drifted\n")
        self.assertEqual(
            gate.main(["sync-tree-manifest", str(tree), "--check"]), 1)

    def test_corrupt_existing_manifest_fails_and_is_left_untouched(self):
        tree = self.make_tree()
        manifest_path = tree / gate.TREE_MANIFEST_NAME
        manifest_path.write_text("{not json\n")
        for check_only in (True, False):
            report = gate.sync_tree_manifest(tree, check_only=check_only)
            self.assertEqual(report.overall, gate.FAIL, report.as_dict())
            self.assertIn("corrupt",
                          self.check(report, "tree_manifest").detail)
            self.assertEqual(manifest_path.read_text(), "{not json\n")

    def test_windows_unsafe_name_blocks_sync(self):
        # A symlink alone no longer blocks sync (slice 7 records it;
        # see test_records_symlinks_without_following_them), but a
        # Windows-unsafe name still does.
        tree = self.make_tree()
        (tree / "CON.txt").write_text("device\n")
        report = gate.sync_tree_manifest(tree)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertIn("CON.txt", self.check(report, "tree_manifest").detail)
        self.assertFalse((tree / gate.TREE_MANIFEST_NAME).exists())

    def test_pending_journal_blocks_sync_and_check(self):
        tree = self.make_tree()
        tx = tree / gate.JOURNAL_DIR_NAME / "tx1"
        tx.mkdir(parents=True)
        (tx / "journal.json").write_text("{}\n")
        for check_only in (True, False):
            report = gate.sync_tree_manifest(tree, check_only=check_only)
            self.assertEqual(report.overall, gate.FAIL, report.as_dict())
            self.assertIn("recover",
                          self.check(report, "tree_manifest").detail)
        self.assertFalse((tree / gate.TREE_MANIFEST_NAME).exists())

    def test_custom_manifest_path_outside_tree(self):
        tree = self.make_tree()
        outside = self.base / "elsewhere" / "inventory.json"
        report = gate.sync_tree_manifest(tree, manifest_path=outside)
        self.assertEqual(report.overall, gate.PASS, report.as_dict())
        self.assertTrue(outside.is_file())
        self.assertFalse((tree / gate.TREE_MANIFEST_NAME).exists())
        check = gate.sync_tree_manifest(tree, manifest_path=outside,
                                        check_only=True)
        self.assertEqual(check.overall, gate.PASS, check.as_dict())

    # -- slice 6: empty directories + executable bit -------------------

    def make_exec(self, path):
        os.chmod(path, 0o755)
        if not (path.stat().st_mode & 0o111):
            self.skipTest("executable bit not reflected on this host")

    def test_records_empty_directories_and_executable_bit(self):
        tree = self.make_tree()
        (tree / "assets/icons").mkdir(parents=True)
        (tree / "nested/only/leaf").mkdir(parents=True)
        (tree / "cache/__pycache__").mkdir(parents=True)
        (tree / "cache/__pycache__/x.pyc").write_bytes(b"\x00")
        script = tree / "tools/demo/run.sh"
        script.write_text("#!/bin/sh\n")
        self.make_exec(script)
        os.chmod(tree / "README.md", 0o644)
        report = gate.sync_tree_manifest(tree)
        self.assertEqual(report.overall, gate.PASS, report.as_dict())
        data = json.loads((tree / gate.TREE_MANIFEST_NAME).read_text())
        self.assertEqual(data["version"], 3)
        # Physically empty only: nested/only is represented by its leaf,
        # and cache/ (ignored content only) is not recorded as empty.
        self.assertEqual(data["empty_directories"],
                         ["assets/icons", "nested/only/leaf"])
        self.assertEqual(data["empty_directory_count"], 2)
        by_path = {f["path"]: f for f in data["files"]}
        self.assertIs(by_path["tools/demo/run.sh"]["executable"], True)
        self.assertIs(by_path["README.md"]["executable"], False)
        check = gate.sync_tree_manifest(tree, check_only=True)
        self.assertEqual(check.overall, gate.PASS, check.as_dict())
        again = gate.sync_tree_manifest(tree)
        self.assertIn("already in sync",
                      self.check(again, "tree_manifest").detail)

    def test_check_names_empty_directory_and_executable_drift(self):
        tree = self.make_tree()
        (tree / "keep-empty").mkdir()
        script = tree / "tools/demo/run.sh"
        script.write_text("#!/bin/sh\n")
        os.chmod(script, 0o644)
        gate.sync_tree_manifest(tree)
        manifest_before = (tree / gate.TREE_MANIFEST_NAME).read_bytes()
        (tree / "brand-new-empty").mkdir()
        (tree / "keep-empty").rmdir()
        self.make_exec(script)
        report = gate.sync_tree_manifest(tree, check_only=True)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertEqual(report.drift["empty_directories_added"],
                         ["brand-new-empty"])
        self.assertEqual(report.drift["empty_directories_removed"],
                         ["keep-empty"])
        self.assertEqual(report.drift["executable_changed"],
                         ["tools/demo/run.sh"])
        # Content did not move, so it is not also "changed".
        self.assertEqual(report.drift["changed"], [])
        detail = self.check(report, "tree_manifest").detail
        for name in ("brand-new-empty", "keep-empty",
                     "tools/demo/run.sh", "executable-bit changed",
                     "empty directories added",
                     "empty directories removed"):
            self.assertIn(name, detail)
        self.assertEqual((tree / gate.TREE_MANIFEST_NAME).read_bytes(),
                         manifest_before)
        # A file appearing inside a recorded empty directory is both a
        # file addition and an empty-directory removal, named as each.
        gate.sync_tree_manifest(tree)
        (tree / "brand-new-empty/f.txt").write_text("x\n")
        report = gate.sync_tree_manifest(tree, check_only=True)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertEqual(report.drift["added"],
                         ["brand-new-empty/f.txt"])
        self.assertEqual(report.drift["empty_directories_removed"],
                         ["brand-new-empty"])
        # Sync absorbs it all; check then passes.
        gate.sync_tree_manifest(tree)
        self.assertEqual(
            gate.sync_tree_manifest(tree, check_only=True).overall,
            gate.PASS)

    def test_v1_manifest_drift_is_named_then_sync_upgrades(self):
        tree = self.make_tree()
        (tree / "empty-here").mkdir()
        script = tree / "tools/demo/run.sh"
        script.write_text("#!/bin/sh\n")
        self.make_exec(script)
        # Hand-write a slice 5 (version 1) manifest: no executable
        # flags, no empty_directories.
        files = []
        for rel in ("README.md", "tools/demo/demo.py",
                    "tools/demo/run.sh"):
            path = tree / rel
            files.append({"path": rel,
                          "sha256": gate.sha256_file(path),
                          "bytes": path.stat().st_size})
        v1 = {"tool": "integration_gate", "kind": "tree-manifest",
              "version": 1, "file_count": len(files),
              "total_bytes": sum(f["bytes"] for f in files),
              "files": files}
        manifest_path = tree / gate.TREE_MANIFEST_NAME
        manifest_path.write_text(json.dumps(v1, indent=2) + "\n")
        report = gate.sync_tree_manifest(tree, check_only=True)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertEqual(report.drift["executable_changed"],
                         ["tools/demo/run.sh"])
        self.assertEqual(report.drift["empty_directories_added"],
                         ["empty-here"])
        self.assertEqual(report.drift["changed"], [])
        synced = gate.sync_tree_manifest(tree)
        self.assertEqual(synced.overall, gate.PASS, synced.as_dict())
        data = json.loads(manifest_path.read_text())
        self.assertEqual(data["version"], 3)
        self.assertEqual(data["empty_directories"], ["empty-here"])
        self.assertEqual(
            gate.sync_tree_manifest(tree, check_only=True).overall,
            gate.PASS)

    def test_v1_manifest_without_exec_or_empty_dirs_upgrades(self):
        tree = self.make_tree()
        for path in tree.rglob("*"):
            if path.is_file():
                os.chmod(path, 0o644)
        gate.sync_tree_manifest(tree)
        manifest_path = tree / gate.TREE_MANIFEST_NAME
        data = json.loads(manifest_path.read_text())
        data["version"] = 1
        del data["empty_directories"], data["empty_directory_count"]
        del data["symlinks"], data["symlink_count"]
        for entry in data["files"]:
            del entry["executable"]
        manifest_path.write_text(json.dumps(data, indent=2) + "\n")
        # No drift to name, but sync still rewrites it as version 3.
        self.assertEqual(
            gate.sync_tree_manifest(tree, check_only=True).overall,
            gate.PASS)
        synced = gate.sync_tree_manifest(tree)
        self.assertEqual(synced.overall, gate.PASS, synced.as_dict())
        self.assertIn("upgraded tree manifest v1 -> v3",
                      self.check(synced, "tree_manifest").detail)
        self.assertEqual(json.loads(manifest_path.read_text())["version"],
                         3)

    def test_corrupt_slice6_fields_fail_and_are_left_untouched(self):
        tree = self.make_tree()
        gate.sync_tree_manifest(tree)
        manifest_path = tree / gate.TREE_MANIFEST_NAME
        good = json.loads(manifest_path.read_text())

        def corrupt(mutate):
            data = json.loads(json.dumps(good))
            mutate(data)
            manifest_path.write_text(json.dumps(data, indent=2) + "\n")
            before = manifest_path.read_bytes()
            for check_only in (True, False):
                report = gate.sync_tree_manifest(
                    tree, check_only=check_only)
                self.assertEqual(report.overall, gate.FAIL,
                                 report.as_dict())
                self.assertIn("corrupt",
                              self.check(report, "tree_manifest").detail)
                self.assertEqual(manifest_path.read_bytes(), before)

        corrupt(lambda d: d["files"][0].update(executable="yes"))
        corrupt(lambda d: d.update(empty_directories="empty"))
        corrupt(lambda d: d.update(
            empty_directories=["dup", "dup"]))
        corrupt(lambda d: d.update(empty_directories=["../escape"]))
        corrupt(lambda d: d.update(empty_directories=["tools"]))
        corrupt(lambda d: d.update(version=4))

    def test_unsafe_or_colliding_empty_directory_blocks_sync(self):
        tree = self.make_tree()
        (tree / "CON").mkdir()
        report = gate.sync_tree_manifest(tree)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertIn("CON", self.check(report, "tree_manifest").detail)
        self.assertFalse((tree / gate.TREE_MANIFEST_NAME).exists())
        (tree / "CON").rmdir()
        # "Foo" empty beside "foo/x.py" is the same directory on a
        # case-insensitive filesystem: recorded emptiness would lie.
        (tree / "Foo").mkdir()
        (tree / "foo").mkdir()
        (tree / "foo/x.py").write_text("X = 1\n")
        report = gate.sync_tree_manifest(tree)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertIn("Foo", self.check(report, "tree_manifest").detail)
        self.assertFalse((tree / gate.TREE_MANIFEST_NAME).exists())


    # -- slice 7: symlink entries + target drift, no-follow ----------

    def make_link(self, path, target):
        try:
            path.symlink_to(target)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks unavailable")

    def test_records_symlinks_without_following_them(self):
        tree = self.make_tree()
        outside = self.base / "outside.txt"
        outside.write_text("SECRET-OUTSIDE\n")
        outside_dir = self.base / "outside-dir"
        outside_dir.mkdir()
        (outside_dir / "inside.py").write_text("INSIDE = 1\n")
        self.make_link(tree / "rel-link", "tools/demo/demo.py")
        self.make_link(tree / "dir-link", "tools/demo")
        self.make_link(tree / "broken-link", "no-such-target")
        self.make_link(tree / "abs-link", str(outside))
        self.make_link(tree / "escape-dir-link", str(outside_dir))
        (tree / "only-link").mkdir()
        self.make_link(tree / "only-link/here", "../README.md")
        report = gate.sync_tree_manifest(tree)
        self.assertEqual(report.overall, gate.PASS, report.as_dict())
        manifest_path = tree / gate.TREE_MANIFEST_NAME
        data = json.loads(manifest_path.read_text())
        self.assertEqual(data["version"], 3)
        self.assertEqual(data["symlinks"], [
            {"path": "abs-link", "target": str(outside)},
            {"path": "broken-link", "target": "no-such-target"},
            {"path": "dir-link", "target": "tools/demo"},
            {"path": "escape-dir-link", "target": str(outside_dir)},
            {"path": "only-link/here", "target": "../README.md"},
            {"path": "rel-link", "target": "tools/demo/demo.py"},
        ])
        self.assertEqual(data["symlink_count"], 6)
        # Nothing was followed: link targets contribute no file
        # entries, outside content is nowhere in the manifest, and
        # a directory holding only a symlink is not empty.
        self.assertEqual([f["path"] for f in data["files"]],
                         ["README.md", "tools/demo/demo.py"])
        self.assertNotIn("SECRET-OUTSIDE", manifest_path.read_text())
        self.assertNotIn("inside.py", manifest_path.read_text())
        self.assertEqual(data["empty_directories"], [])
        self.assertEqual(
            gate.sync_tree_manifest(tree, check_only=True).overall,
            gate.PASS)
        again = gate.sync_tree_manifest(tree)
        self.assertIn("already in sync",
                      self.check(again, "tree_manifest").detail)

    def test_check_names_symlink_target_drift_and_type_changes(self):
        tree = self.make_tree()
        (tree / "c.txt").write_text("C\n")
        self.make_link(tree / "a-link", "README.md")
        self.make_link(tree / "b-link", "tools/demo/demo.py")
        gate.sync_tree_manifest(tree)
        manifest_before = (tree / gate.TREE_MANIFEST_NAME).read_bytes()
        # Retarget one link, remove one, add one, and replace a
        # regular file with a symlink at the same path.
        (tree / "a-link").unlink()
        self.make_link(tree / "a-link", "tools/demo/demo.py")
        (tree / "b-link").unlink()
        self.make_link(tree / "d-link", "README.md")
        (tree / "c.txt").unlink()
        self.make_link(tree / "c.txt", "README.md")
        report = gate.sync_tree_manifest(tree, check_only=True)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertEqual(report.drift["symlink_target_changed"],
                         ["a-link"])
        self.assertEqual(report.drift["symlinks_removed"], ["b-link"])
        self.assertEqual(report.drift["symlinks_added"],
                         ["c.txt", "d-link"])
        # The kind change is named on both sides.
        self.assertEqual(report.drift["removed"], ["c.txt"])
        self.assertEqual(report.drift["added"], [])
        detail = self.check(report, "tree_manifest").detail
        for name in ("a-link", "b-link", "c.txt", "d-link",
                     "symlink target changed", "symlinks added",
                     "symlinks removed"):
            self.assertIn(name, detail)
        self.assertEqual((tree / gate.TREE_MANIFEST_NAME).read_bytes(),
                         manifest_before)
        # Sync absorbs it all; check then passes.
        gate.sync_tree_manifest(tree)
        self.assertEqual(
            gate.sync_tree_manifest(tree, check_only=True).overall,
            gate.PASS)

    def test_manifest_symlink_is_never_read_or_written_through(self):
        tree = self.make_tree()
        victim = self.base / "victim.json"
        victim.write_text("VICTIM\n")
        self.make_link(tree / gate.TREE_MANIFEST_NAME, str(victim))
        for check_only in (True, False):
            report = gate.sync_tree_manifest(tree,
                                             check_only=check_only)
            self.assertEqual(report.overall, gate.FAIL,
                             report.as_dict())
            self.assertIn("symlink",
                          self.check(report, "tree_manifest").detail)
            self.assertEqual(victim.read_text(), "VICTIM\n")
            self.assertTrue(
                (tree / gate.TREE_MANIFEST_NAME).is_symlink())
        (tree / gate.TREE_MANIFEST_NAME).unlink()
        # A custom manifest path that is a symlink is refused too,
        # wherever it points.
        custom = self.base / "custom-manifest.json"
        self.make_link(custom, str(victim))
        report = gate.sync_tree_manifest(tree, manifest_path=custom)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertEqual(victim.read_text(), "VICTIM\n")
        # And a manifest path passing through a symlinked directory
        # inside the tree never writes outside the tree.
        outside_dir = self.base / "elsewhere"
        outside_dir.mkdir()
        self.make_link(tree / "escape", str(outside_dir))
        report = gate.sync_tree_manifest(
            tree, manifest_path=tree / "escape/inventory.json")
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertIn("escape",
                      self.check(report, "tree_manifest").detail)
        self.assertFalse((outside_dir / "inventory.json").exists())

    def test_v2_manifest_without_symlinks_names_link_drift(self):
        tree = self.make_tree()
        self.make_link(tree / "link", "README.md")
        gate.sync_tree_manifest(tree)
        manifest_path = tree / gate.TREE_MANIFEST_NAME
        data = json.loads(manifest_path.read_text())
        # Hand-downgrade to a slice 6 (version 2) manifest: it could
        # not record the symlink, so --check names it as added and
        # sync upgrades the manifest to version 3.
        data["version"] = 2
        del data["symlinks"], data["symlink_count"]
        manifest_path.write_text(json.dumps(data, indent=2) + "\n")
        report = gate.sync_tree_manifest(tree, check_only=True)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertEqual(report.drift["symlinks_added"], ["link"])
        synced = gate.sync_tree_manifest(tree)
        self.assertEqual(synced.overall, gate.PASS, synced.as_dict())
        data = json.loads(manifest_path.read_text())
        self.assertEqual(data["version"], 3)
        self.assertEqual(data["symlinks"],
                         [{"path": "link", "target": "README.md"}])
        self.assertEqual(
            gate.sync_tree_manifest(tree, check_only=True).overall,
            gate.PASS)

    def test_corrupt_slice7_symlink_fields_fail_and_are_untouched(self):
        tree = self.make_tree()
        gate.sync_tree_manifest(tree)
        manifest_path = tree / gate.TREE_MANIFEST_NAME
        good = json.loads(manifest_path.read_text())

        def corrupt(mutate):
            data = json.loads(json.dumps(good))
            mutate(data)
            manifest_path.write_text(json.dumps(data, indent=2) + "\n")
            before = manifest_path.read_bytes()
            for check_only in (True, False):
                report = gate.sync_tree_manifest(
                    tree, check_only=check_only)
                self.assertEqual(report.overall, gate.FAIL,
                                 report.as_dict())
                self.assertIn("corrupt",
                              self.check(report, "tree_manifest").detail)
                self.assertEqual(manifest_path.read_bytes(), before)

        corrupt(lambda d: d.update(symlinks="link"))
        corrupt(lambda d: d.update(symlinks=[{"path": "x"}]))
        corrupt(lambda d: d.update(
            symlinks=[{"path": "x", "target": ""}]))
        corrupt(lambda d: d.update(
            symlinks=[{"path": "x", "target": 42}]))
        corrupt(lambda d: d.update(symlinks=[
            {"path": "x", "target": "a"},
            {"path": "x", "target": "b"}]))
        corrupt(lambda d: d.update(
            symlinks=[{"path": "../escape", "target": "a"}]))
        # The same path recorded as file and symlink, and a symlink
        # recorded as containing recorded files, describe no tree.
        corrupt(lambda d: d.update(
            symlinks=[{"path": "README.md", "target": "a"}]))
        corrupt(lambda d: d.update(
            symlinks=[{"path": "tools", "target": "a"}]))
        corrupt(lambda d: d.update(version=4))

    def test_unsafe_or_colliding_symlink_blocks_sync(self):
        tree = self.make_tree()
        self.make_link(tree / "CON", "README.md")
        report = gate.sync_tree_manifest(tree)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertIn("CON", self.check(report, "tree_manifest").detail)
        self.assertFalse((tree / gate.TREE_MANIFEST_NAME).exists())
        (tree / "CON").unlink()
        # A symlink "Foo" beside "foo/x.py" is the same directory on
        # a case-insensitive filesystem: recording both would lie.
        (tree / "foo").mkdir()
        (tree / "foo/x.py").write_text("X = 1\n")
        self.make_link(tree / "Foo", "README.md")
        report = gate.sync_tree_manifest(tree)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertIn("Foo", self.check(report, "tree_manifest").detail)
        self.assertFalse((tree / gate.TREE_MANIFEST_NAME).exists())


    # -- slice 8: inventory stability while hashing/recording ------

    def make_min_tree(self, files=None):
        tree = self.base / "tree8"
        tree.mkdir()
        for rel, body in (files or {}).items():
            path = tree / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(body, bytes):
                path.write_bytes(body)
            else:
                path.write_text(body)
        return tree

    def inject_on_read(self, call_number, mutate):
        """Patch os.read so mutate() runs mid-hash, after the
        call_number-th chunk has been read (1 = first chunk)."""
        real_read = os.read
        calls = {"n": 0}

        def fake_read(fd, size):
            chunk = real_read(fd, size)
            calls["n"] += 1
            if calls["n"] == call_number:
                mutate()
            return chunk

        return mock.patch.object(gate.os, "read",
                                 side_effect=fake_read)

    def test_file_appended_during_hashing_fails_writing_nothing(self):
        # Over one read chunk, so the append lands while hashing is
        # genuinely in flight, not after it.
        tree = self.make_min_tree(
            {"a.bin": b"A" * (1024 * 1024 + 10)})
        manifest_path = tree / gate.TREE_MANIFEST_NAME

        def append():
            with open(tree / "a.bin", "ab") as fh:
                fh.write(b"B" * 10)

        with self.inject_on_read(1, append):
            report = gate.sync_tree_manifest(tree)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        detail = self.check(report, "tree_manifest").detail
        self.assertIn("a.bin", detail)
        self.assertIn("changed during inventory", detail)
        self.assertFalse(manifest_path.exists())
        # Writers stopped: the same tree syncs cleanly and records
        # the appended version exactly.
        report = gate.sync_tree_manifest(tree)
        self.assertEqual(report.overall, gate.PASS, report.as_dict())
        data = json.loads(manifest_path.read_text())
        self.assertEqual(data["files"][0]["bytes"],
                         1024 * 1024 + 20)
        self.assertEqual(
            data["files"][0]["sha256"],
            gate.sha256_bytes(b"A" * (1024 * 1024 + 10) + b"B" * 10))
        # --check is the same: a change during check hashing FAILs
        # as changed-during-inventory (not ordinary drift) and the
        # manifest stays byte-identical.
        before = manifest_path.read_bytes()
        with self.inject_on_read(1, append):
            report = gate.sync_tree_manifest(tree, check_only=True)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertIn("changed during inventory",
                      self.check(report, "tree_manifest").detail)
        self.assertEqual(manifest_path.read_bytes(), before)
        gate.sync_tree_manifest(tree)
        self.assertEqual(
            gate.sync_tree_manifest(tree, check_only=True).overall,
            gate.PASS)

    def test_same_size_overwrite_during_hashing_caught_by_ctime(self):
        content = b"A" * (1024 * 1024 + 5)
        tree = self.make_min_tree({"a.bin": content})
        path = tree / "a.bin"
        original = path.stat()

        def overwrite_same_size():
            # Rewrite the already-read head in place, same size,
            # and restore atime/mtime: only ctime can betray this.
            with open(path, "r+b") as fh:
                fh.write(b"B" * 100)
            os.utime(path, ns=(original.st_atime_ns,
                               original.st_mtime_ns))

        with self.inject_on_read(1, overwrite_same_size):
            report = gate.sync_tree_manifest(tree)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        detail = self.check(report, "tree_manifest").detail
        self.assertIn("a.bin", detail)
        self.assertIn("changed during inventory", detail)
        self.assertIn("ctime", detail)
        self.assertEqual(path.stat().st_size, len(content))
        self.assertEqual(path.stat().st_mtime_ns,
                         original.st_mtime_ns)
        self.assertFalse((tree / gate.TREE_MANIFEST_NAME).exists())
        # Clean re-sync records the overwritten version.
        self.assertEqual(gate.sync_tree_manifest(tree).overall,
                         gate.PASS)
        data = json.loads(
            (tree / gate.TREE_MANIFEST_NAME).read_text())
        self.assertEqual(
            data["files"][0]["sha256"],
            gate.sha256_bytes(b"B" * 100 + content[100:]))

    def test_file_replaced_by_regular_file_during_hashing_fails(self):
        tree = self.make_min_tree({"a.txt": "OLD\n"})
        replacement = self.base / "replacement.txt"
        replacement.write_text("NEW\n")

        def replace():
            os.replace(replacement, tree / "a.txt")

        with self.inject_on_read(1, replace):
            report = gate.sync_tree_manifest(tree)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        detail = self.check(report, "tree_manifest").detail
        self.assertIn("a.txt", detail)
        self.assertIn("changed during inventory", detail)
        self.assertIn("identity", detail)
        self.assertFalse((tree / gate.TREE_MANIFEST_NAME).exists())
        # The concurrent version is preserved, never overwritten,
        # and a clean re-sync records it.
        self.assertEqual((tree / "a.txt").read_text(), "NEW\n")
        self.assertEqual(gate.sync_tree_manifest(tree).overall,
                         gate.PASS)
        data = json.loads(
            (tree / gate.TREE_MANIFEST_NAME).read_text())
        self.assertEqual(data["files"][0]["sha256"],
                         gate.sha256_bytes(b"NEW\n"))

    def test_file_replaced_by_symlink_during_hashing_not_followed(self):
        tree = self.make_min_tree({"a.txt": "OLD\n"})
        victim = self.base / "victim.txt"
        victim.write_text("SECRET-OUTSIDE\n")

        def replace_with_link():
            (tree / "a.txt").unlink()
            self.make_link(tree / "a.txt", str(victim))

        with self.inject_on_read(1, replace_with_link):
            report = gate.sync_tree_manifest(tree)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        detail = self.check(report, "tree_manifest").detail
        self.assertIn("a.txt", detail)
        self.assertIn("changed during inventory", detail)
        self.assertIn("symlink", detail)
        self.assertIn("not followed", detail)
        self.assertFalse((tree / gate.TREE_MANIFEST_NAME).exists())
        self.assertEqual(victim.read_text(), "SECRET-OUTSIDE\n")
        self.assertTrue((tree / "a.txt").is_symlink())
        # Clean re-sync records the link by target only; the
        # victim's content is nowhere in the manifest.
        self.assertEqual(gate.sync_tree_manifest(tree).overall,
                         gate.PASS)
        manifest_text = (tree / gate.TREE_MANIFEST_NAME).read_text()
        self.assertNotIn("SECRET-OUTSIDE", manifest_text)
        data = json.loads(manifest_text)
        self.assertEqual(data["symlinks"],
                         [{"path": "a.txt", "target": str(victim)}])
        self.assertEqual(data["files"], [])

    def test_symlink_retargeted_during_recording_fails(self):
        tree = self.make_min_tree()
        self.make_link(tree / "link", "one.txt")
        real_readlink = os.readlink
        calls = {"n": 0}

        def retarget_on_first_readlink(path):
            calls["n"] += 1
            if calls["n"] == 1:
                # Retarget between the two readlinks, but answer
                # the first with the target it raced with.
                (tree / "link").unlink()
                self.make_link(tree / "link", "two.txt")
                return "one.txt"
            return real_readlink(path)

        with mock.patch.object(
                gate.os, "readlink",
                side_effect=retarget_on_first_readlink):
            report = gate.sync_tree_manifest(tree)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        detail = self.check(report, "tree_manifest").detail
        self.assertIn("link", detail)
        self.assertIn("changed during inventory", detail)
        self.assertIn("target", detail)
        self.assertFalse((tree / gate.TREE_MANIFEST_NAME).exists())
        self.assertEqual(os.readlink(tree / "link"), "two.txt")
        # Clean re-sync records the settled target.
        self.assertEqual(gate.sync_tree_manifest(tree).overall,
                         gate.PASS)
        data = json.loads(
            (tree / gate.TREE_MANIFEST_NAME).read_text())
        self.assertEqual(data["symlinks"],
                         [{"path": "link", "target": "two.txt"}])
        self.assertEqual(
            gate.sync_tree_manifest(tree, check_only=True).overall,
            gate.PASS)

    def test_change_after_recording_before_inventory_ends_fails(self):
        # a.txt and link are recorded first, m-empty is recorded as
        # an empty directory, then hashing z-dir/z.txt (the third
        # os.read: a.txt chunk, a.txt EOF, z.txt chunk) is when a
        # concurrent writer changes all three earlier entries.
        tree = self.make_min_tree(
            {"a.txt": "A\n", "z-dir/z.txt": "Z\n"})
        self.make_link(tree / "link", "a.txt")
        (tree / "m-empty").mkdir()

        def mutate_recorded():
            with open(tree / "a.txt", "a") as fh:
                fh.write("changed\n")
            (tree / "link").unlink()
            self.make_link(tree / "link", "z-dir/z.txt")
            (tree / "m-empty/new.txt").write_text("N\n")

        with self.inject_on_read(3, mutate_recorded):
            report = gate.sync_tree_manifest(tree)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        detail = self.check(report, "tree_manifest").detail
        self.assertIn("changed during inventory", detail)
        for name in ("a.txt", "link", "m-empty"):
            self.assertIn(name, detail)
        self.assertFalse((tree / gate.TREE_MANIFEST_NAME).exists())
        # Settled tree syncs cleanly with the new state recorded.
        self.assertEqual(gate.sync_tree_manifest(tree).overall,
                         gate.PASS)
        data = json.loads(
            (tree / gate.TREE_MANIFEST_NAME).read_text())
        self.assertEqual(data["symlinks"],
                         [{"path": "link", "target": "z-dir/z.txt"}])
        self.assertEqual(data["empty_directories"], [])
        self.assertEqual(
            [f["path"] for f in data["files"]],
            ["a.txt", "m-empty/new.txt", "z-dir/z.txt"])

    def test_entry_appearing_in_inventoried_directory_fails(self):
        # Root is inventoried first (z.txt: reads 1-2), then sub/
        # (a.txt: read 3); during that hash, new entries appear in
        # both already-visited directories.
        tree = self.make_min_tree(
            {"z.txt": "Z\n", "sub/a.txt": "A\n"})

        def add_entries():
            (tree / "new-root.txt").write_text("R\n")
            (tree / "sub/new.txt").write_text("N\n")

        with self.inject_on_read(3, add_entries):
            report = gate.sync_tree_manifest(tree)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        detail = self.check(report, "tree_manifest").detail
        self.assertIn("changed during inventory", detail)
        self.assertIn("entries appeared", detail)
        self.assertIn("new-root.txt", detail)
        self.assertIn("new.txt", detail)
        self.assertFalse((tree / gate.TREE_MANIFEST_NAME).exists())
        self.assertEqual(gate.sync_tree_manifest(tree).overall,
                         gate.PASS)
        data = json.loads(
            (tree / gate.TREE_MANIFEST_NAME).read_text())
        self.assertEqual(
            [f["path"] for f in data["files"]],
            ["new-root.txt", "sub/a.txt", "sub/new.txt", "z.txt"])

    def test_ignored_churn_during_inventory_does_not_fail(self):
        # __pycache__/bytecode churn is ignored content: it moves
        # the root directory's timestamps but makes no recorded
        # entry a lie, so the inventory still PASSes.
        tree = self.make_min_tree({"a.txt": "A\n"})

        def churn_ignored():
            (tree / "__pycache__").mkdir()
            (tree / "__pycache__/a.pyc").write_bytes(b"\x00\x01")
            (tree / "stray.pyc").write_bytes(b"\x00\x02")

        with self.inject_on_read(1, churn_ignored):
            report = gate.sync_tree_manifest(tree)
        self.assertEqual(report.overall, gate.PASS, report.as_dict())
        data = json.loads(
            (tree / gate.TREE_MANIFEST_NAME).read_text())
        self.assertEqual([f["path"] for f in data["files"]],
                         ["a.txt"])
        self.assertEqual(
            gate.sync_tree_manifest(tree, check_only=True).overall,
            gate.PASS)


class TestVerifyAllLanes(GateTestCase):
    """Slice 5: discovery + one-batch gating of every lane delivery."""

    def named_lane(self, parent, dirname, lane_id, files,
                   with_tests=True):
        root = parent / dirname
        root.mkdir(parents=True)
        for rel, body in files.items():
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body, encoding="utf-8")
        if with_tests:
            path = root / f"tools/{dirname}/tests/test_{dirname}.py"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(PASSING_TEST, encoding="utf-8")
        manifest = gate.build_manifest(
            root, lane=lane_id, owner="Tester", reviewer="Reviewer",
            allowed_prefixes=["tools/"], test_command=None)
        (root / "manifest.json").write_text(
            json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        return root

    def multi_check(self, report, name):
        return next(c for c in report.checks if c.name == name)

    def test_discovers_zip_and_dir_applies_all_and_syncs_tree(self):
        deliveries = self.base / "deliveries"
        deliveries.mkdir()
        a = self.named_lane(deliveries, "aaa", "I-A",
                            {"tools/aaa/a.py": "A = 1\n"})
        b_src = self.named_lane(self.base / "src", "bbb", "I-B",
                                {"tools/bbb/b.py": "B = 1\n"})
        gate.pack(b_src, deliveries / "bbb.zip")
        # Non-deliveries are ignored, not gated.
        (deliveries / "notes.txt").write_text("not a delivery\n")
        (deliveries / "empty-dir").mkdir()
        self.assertEqual(
            [p.name for p in gate.discover_lane_deliveries(deliveries)],
            ["aaa", "bbb.zip"])
        tree = self.base / "tree"
        tree.mkdir()
        report = gate.verify_all_lanes(deliveries, apply_to=tree,
                                       sync_tree=True, timeout=60)
        self.assertEqual(report.overall, gate.PASS, report.as_dict())
        self.assertEqual(report.mode, "verify-all-lanes")
        self.assertEqual(self.multi_check(report, "discovery").status,
                         gate.PASS)
        self.assertEqual(self.multi_check(report, "lane_uniqueness").status,
                         gate.PASS)
        self.assertEqual(self.multi_check(report, "tree_manifest").status,
                         gate.PASS)
        self.assertEqual((tree / "tools/aaa/a.py").read_text(), "A = 1\n")
        self.assertEqual((tree / "tools/bbb/b.py").read_text(), "B = 1\n")
        # The synced tree manifest inventories exactly the merged tree.
        check = gate.sync_tree_manifest(tree, check_only=True)
        self.assertEqual(check.overall, gate.PASS, check.as_dict())
        data = json.loads((tree / gate.TREE_MANIFEST_NAME).read_text())
        self.assertIn("tools/aaa/a.py",
                      [f["path"] for f in data["files"]])
        self.assertNotIn(gate.TREE_MANIFEST_NAME,
                         [f["path"] for f in data["files"]])
        # Drift after the merge is caught by --check.
        (tree / "tools/bbb/b.py").write_text("B = 2\n")
        drifted = gate.sync_tree_manifest(tree, check_only=True)
        self.assertEqual(drifted.overall, gate.FAIL)
        self.assertEqual(drifted.drift["changed"], ["tools/bbb/b.py"])

    def test_empty_root_fails_and_writes_nothing(self):
        deliveries = self.base / "deliveries"
        deliveries.mkdir()
        (deliveries / "readme.txt").write_text("nothing here\n")
        tree = self.base / "tree"
        tree.mkdir()
        report = gate.verify_all_lanes(deliveries, apply_to=tree,
                                       timeout=60)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertEqual(self.multi_check(report, "deliveries").status,
                         gate.FAIL)
        self.assertEqual(list(tree.iterdir()), [])
        missing = gate.verify_all_lanes(self.base / "nope", timeout=60)
        self.assertEqual(missing.overall, gate.FAIL)

    def test_duplicate_lane_ids_block_apply_but_still_gate(self):
        deliveries = self.base / "deliveries"
        deliveries.mkdir()
        self.named_lane(deliveries, "one", "I-DUP",
                        {"tools/one/a.py": "A = 1\n"})
        self.named_lane(deliveries, "two", "I-DUP",
                        {"tools/two/b.py": "B = 1\n"})
        tree = self.base / "tree"
        tree.mkdir()
        report = gate.verify_all_lanes(deliveries, apply_to=tree,
                                       timeout=60)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertEqual(self.multi_check(report, "lane_uniqueness").status,
                         gate.FAIL)
        self.assertIn("I-DUP",
                      self.multi_check(report, "lane_uniqueness").detail)
        self.assertEqual(len(report.lanes), 2)  # both still gated
        self.assertEqual(list(tree.iterdir()), [])  # nothing applied

    def test_failing_lane_blocks_whole_batch(self):
        deliveries = self.base / "deliveries"
        deliveries.mkdir()
        self.named_lane(deliveries, "good", "I-GOOD",
                        {"tools/good/g.py": "G = 1\n"})
        bad = self.named_lane(deliveries, "zbad", "I-BAD",
                              {"tools/zbad/z.py": "Z = 1\n"})
        (bad / "tools/zbad/z.py").write_text("Z = tampered\n")
        tree = self.base / "tree"
        tree.mkdir()
        report = gate.verify_all_lanes(deliveries, apply_to=tree,
                                       sync_tree=True, timeout=60)
        self.assertEqual(report.overall, gate.FAIL, report.as_dict())
        self.assertEqual(list(tree.iterdir()), [])
        self.assertEqual(self.multi_check(report, "tree_manifest").status,
                         gate.NOT_RUN)

    def test_root_that_is_a_delivery_and_sync_without_apply_fails(self):
        lane = self.named_lane(self.base, "solo", "I-SOLO",
                               {"tools/solo/s.py": "S = 1\n"})
        self.assertEqual(gate.discover_lane_deliveries(lane), [lane])
        report = gate.verify_all_lanes(lane, timeout=60)
        self.assertEqual(report.overall, gate.PASS, report.as_dict())
        bad = gate.verify_all_lanes(lane, sync_tree=True, timeout=60)
        self.assertEqual(bad.overall, gate.FAIL, bad.as_dict())
        self.assertIn("--apply-to",
                      self.multi_check(bad, "tree_manifest").detail)

    def test_cli_verify_all_lanes(self):
        deliveries = self.base / "deliveries"
        deliveries.mkdir()
        self.named_lane(deliveries, "aaa", "I-A",
                        {"tools/aaa/a.py": "A = 1\n"})
        tree = self.base / "tree"
        tree.mkdir()
        code = gate.main(["verify-all-lanes", str(deliveries),
                          "--apply-to", str(tree),
                          "--sync-tree-manifest"])
        self.assertEqual(code, 0)
        self.assertTrue((tree / "tools/aaa/a.py").is_file())
        self.assertTrue((tree / gate.TREE_MANIFEST_NAME).is_file())


if __name__ == "__main__":
    unittest.main()
