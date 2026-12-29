#!/usr/bin/env python3
"""Staging-apply + integration gate for Majlis implementation lanes (I-02).

Standard library only. No network, no shell, no third-party dependency.

A lane delivery is one ZIP (or a directory with the same layout) containing
``manifest.json`` at its root plus the lane files at their tree paths, e.g.
``tools/integration/integration_gate.py``. The manifest declares the lane,
owner, reviewer, the exclusive allowed path prefixes, an optional test
command (argv list, never a shell string), and every delivered file with its
SHA-256 and byte size. The manifest itself is not listed in ``files`` (a file
cannot carry its own hash).

Commands
--------
manifest  Generate manifest.json for a lane directory.
pack      Build a deterministic ZIP from a lane directory + its manifest.
verify    Stage a ZIP/directory safely, verify manifest/hashes/paths, run
          the available tests inside staging, and optionally apply the
          verified files into a target tree. Emits a JSON report whose
          checks are PASS / FAIL / NOT_RUN, kept strictly separate.
verify-multi
          The same gate for several deliveries at once, applied in the
          declared order (slice 3): every delivery is staged, verified
          and tested before anything is written; path conflicts between
          deliveries are detected before writing; and a failure during
          the apply rolls the whole tree back to its pre-apply state.
recover   Roll back an interrupted apply from its durable recovery
          journal (slice 4), or clean a journal whose apply committed.
sync-tree-manifest
          Write (or, with --check, verify) tree-manifest.json: a
          deterministic inventory of the whole merged tree (slice 5;
          slice 6 adds each file's executable bit and the empty
          directories; slice 7 records symlink entries and their
          targets without ever following them; slice 8 fails the
          inventory explicitly when a file, symlink or directory
          changes while it is being inventoried/hashed), so drift
          after a merge is detectable.
verify-all-lanes
          Discover every lane delivery in a directory (ZIPs and
          directories carrying manifest.json, sorted by name) and gate
          them all as one batch (slice 5), optionally applying into a
          tree and then syncing its tree manifest.

Gate rules
----------
- Overall PASS requires every structural check PASS *and* tests PASS.
- Tests that cannot run (none found, runner missing) are NOT_RUN, and the
  overall result is then NOT_RUN -- never silently upgraded to PASS.
- Any FAIL makes the overall result FAIL.
- Apply happens only after a PASS (or, with the explicit
  ``--allow-not-run-apply`` flag, after NOT_RUN). A FAIL never applies.
- Archive safety: absolute paths, ``..`` traversal, backslash separators,
  Windows drive/UNC/ADS forms, reserved device names, trailing dot/space
  components and other Win32-illegal names (rejected on every host, so a
  delivery staged on Linux cannot become a different file on Windows),
  duplicate entries, symlinks, oversized entries and zip-bomb ratios are
  rejected before anything is extracted.
- Test discovery (slice 2): Python unittest, then cargo, npm and flutter,
  shallowest real package first, generated/vendor trees (``target/``,
  ``node_modules/``, ``build/``, ``.dart_tool/`` ...) never mistaken for a
  package. Discovered commands run offline (``cargo test --offline``,
  ``npm --offline test``, ``flutter test --no-pub``); a nested flutter
  package runs with that package as its working directory. On Windows a
  ``.bat``/``.cmd`` runner shim (npm, flutter) is invoked through
  ``%COMSPEC% /d /s /c`` with quoted argv, and argv that cmd.exe would
  reinterpret (``%``, ``"``, newlines) is refused as NOT_RUN.
- Apply preflights every destination first: an existing different file
  blocks the whole apply unless ``--force-overwrite`` is given, so an apply
  is never partial because of a conflict discovered halfway.
- Multi-lane apply (slice 3): deliveries apply in the order declared on
  the command line, and only after *every* delivery passed its gate.
  Before any write, path conflicts across deliveries are rejected: the
  same path with different content, paths differing only in case (they
  collide on Windows/macOS filesystems), and a path delivered as a file
  that another delivery needs as a directory. The same path with
  identical content is applied once. If any write or the post-apply
  hash check fails, overwritten files are restored, newly created
  files are removed and directories created by the apply are removed
  again -- the tree is left exactly as it was, and the report says so
  (a rollback that itself fails is a loud FAIL naming the paths it
  could not restore).
- Durable recovery journal (slice 4, single and multi apply alike):
  before the first target write, a journal under
  ``<target>/.integration-gate-journal/<txid>/`` records every
  destination's pre-apply hash (or absence), the new hash, directories
  the apply will create, and a backup snapshot of every file it would
  overwrite. Journal and backups are fsynced before any target file is
  touched, each applied file is recorded in the journal, and a
  ``committed`` marker is fsynced after the post-apply hash check;
  only then is the journal removed. A process kill mid-apply therefore
  leaves a journal that ``recover`` rolls back exactly (restoring
  overwritten files, removing created ones), while a committed
  journal is simply cleaned and the applied tree kept. A pending
  journal blocks any new apply until ``recover`` has run. Recovery
  never guesses: a file whose current hash matches neither its
  pre-apply nor its applied hash was changed concurrently and is left
  untouched, the journal is kept, and recovery FAILs naming it; a
  corrupt journal likewise FAILs and is kept.
- Concurrent-modification detection (slice 4): every destination's
  pre-apply state is captured at preflight and re-checked after the
  journal is prepared, again immediately before each file write
  (including ancestor directories turning into files/symlinks), and
  by the post-apply hash check. A target changed by someone else in
  between aborts the apply: the concurrent content is preserved,
  files already written by this apply are rolled back, and the report
  names the changed path. (The check-then-replace window itself
  cannot be closed portably; see README NOT_TESTED.)
- Tree-manifest sync (slice 5): the manifest is deterministic (sorted
  paths, no timestamp), excludes itself, the recovery journal, .git and
  __pycache__, and is written atomically; an unchanged tree is not
  rewritten. --check never writes: drift (added/removed/changed) FAILs
  naming the paths, a missing manifest is NOT_RUN, and a corrupt
  existing manifest FAILs in both modes and is never silently
  overwritten. Windows-unsafe names and case-only path collisions in
  the tree FAIL the sync, and a pending recovery journal blocks it --
  a half-applied tree must be recovered, not inventoried.
  Slice 6 (manifest version 2) also records each file's executable bit
  (any of 0o111) and every physically empty directory; --check names
  executable-bit changes and empty-directory additions/removals as
  their own drift kinds. Slice 7 (manifest version 3) records every
  symlink as a ``symlinks`` entry carrying its path and verbatim
  target string (relative, absolute, escaping or dangling alike);
  --check names symlink additions/removals and target changes as
  their own drift kinds. Recording is strictly no-follow: a link is
  read with readlink only, never descended into, hashed through or
  written through, regular files are hashed through an O_NOFOLLOW
  descriptor where the platform has one, and a manifest path that is
  itself a symlink -- or that passes through a symlink inside the
  tree -- FAILs untouched instead of being read or written through
  a link that may exit the tree. The recorded target is inventory
  data only: this tool never recreates links, and symlinks in lane
  deliveries or apply destinations are still rejected as before.
  Slice 8 (same manifest version 3 -- stability is an inventory
  property, not new recorded data) captures a metadata signature
  (identity, kind/mode, size, mtime/ctime in ns, link count; never
  atime) for every regular file and symlink, compares it from
  first sight through hashing/readlink, counts the bytes actually
  read against the size, and re-verifies every recorded signature
  and symlink target, each empty directory's emptiness and each
  visited directory's identity and non-ignored listing once the
  walk finishes. Any change -- a file appended to, overwritten in
  place (even same-size with its mtime restored: ctime still
  moves), replaced by another file or by a symlink, a link
  retargeted, an entry appearing in a visited/empty directory --
  FAILs naming the path as changed during inventory, in sync and
  --check alike, and nothing is written; re-run after writers
  stop. Links are still never followed to detect this:
  lstat/readlink and an O_NOFOLLOW descriptor only.
  Version 1 and 2 manifests stay readable: missing executable bits
  count as not-executable, a missing empty-directory list as empty
  and a missing symlink list as empty, so --check names exactly that
  drift and the next sync upgrades the manifest to version 3. An
  unknown manifest version is corrupt, never guessed at.
- Verify-all-lanes (slice 5): discovery is one level deep and
  deterministic (name order); a root that is itself a delivery gates as
  that one delivery. No deliveries found FAILs. Two deliveries
  declaring the same lane id FAIL before anything is applied (the same
  lane delivered twice is ambiguous, even if paths do not conflict).
  Otherwise the batch is exactly verify-multi: every lane gated first,
  conflicts before writing, journaled apply, rollback on failure.
  --sync-tree-manifest runs only after a successful apply; if that
  sync then fails, the overall result FAILs loudly naming that the
  files were applied but the tree manifest was not synced.
- Backup disk-full fail-safe (slice 4): free space for the backup
  snapshot plus the largest file plus the journal is checked before
  anything is written, and any failure while snapshotting backups or
  writing the journal (ENOSPC included) aborts before the first target
  write with nothing written. Disk-full during the apply itself rolls
  back the files already written, as any write failure does.

Exit codes: 0 = PASS, 1 = FAIL, 2 = NOT_RUN (for recover: no pending
journal), 3 = usage / IO error.
"""

from __future__ import annotations

import argparse
import errno
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import uuid
import zipfile
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

PASS, FAIL, NOT_RUN = "PASS", "FAIL", "NOT_RUN"
MANIFEST_NAME = "manifest.json"
# Durable recovery journal lives inside the target tree so a later
# `recover` run finds it without extra state; removed after commit.
JOURNAL_DIR_NAME = ".integration-gate-journal"
TREE_MANIFEST_NAME = "tree-manifest.json"
MAX_ENTRY_BYTES = 64 * 1024 * 1024          # 64 MiB per file
MAX_TOTAL_BYTES = 256 * 1024 * 1024         # 256 MiB unpacked
MAX_RATIO = 200                             # unpacked / packed per entry
IGNORED_PARTS = {"__pycache__", ".git", ".DS_Store", JOURNAL_DIR_NAME}
IGNORED_SUFFIXES = {".pyc", ".pyo"}
# Trees that may contain a stray Cargo.toml / package.json / pubspec.yaml /
# test_*.py copy but are never the delivered package itself.
DISCOVERY_IGNORED_PARTS = IGNORED_PARTS | {
    "target", "node_modules", ".dart_tool", ".pub-cache", "build",
    ".venv", "venv", ".tox", "dist", "coverage",
}
# Win32 reserved device names: reserved with any extension, any case
# (CON.txt is the console, not a file), on every Windows filesystem API.
WINDOWS_RESERVED_NAMES = (
    {"CON", "PRN", "AUX", "NUL"}
    | {f"COM{i}" for i in range(0, 10)}
    | {f"LPT{i}" for i in range(0, 10)}
)
WINDOWS_ILLEGAL_CHARS = set('<>:"|?*')
# The script `npm init` writes when no test exists: running it would report
# FAIL for "no tests", which this gate must report as NOT_RUN instead.
NPM_PLACEHOLDER_TEST = 'echo "Error: no test specified" && exit 1' 


# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------

def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


@dataclass
class Check:
    name: str
    status: str
    detail: str = ""

    def as_dict(self) -> dict:
        return {"name": self.name, "status": self.status, "detail": self.detail}


@dataclass
class Report:
    source: str
    lane: str = ""
    checks: list[Check] = field(default_factory=list)
    applied: list[str] = field(default_factory=list)
    journal_kept: str | None = None
    drift: dict | None = None
    test_command: list[str] | None = None
    test_output_tail: str = ""

    def add(self, name: str, status: str, detail: str = "") -> Check:
        check = Check(name, status, detail)
        self.checks.append(check)
        return check

    @property
    def overall(self) -> str:
        statuses = {c.status for c in self.checks}
        if FAIL in statuses:
            return FAIL
        if NOT_RUN in statuses or not self.checks:
            return NOT_RUN
        return PASS

    def as_dict(self) -> dict:
        return {
            "tool": "integration_gate",
            "source": self.source,
            "lane": self.lane,
            "overall": self.overall,
            "checks": [c.as_dict() for c in self.checks],
            "applied": self.applied,
            "journal_kept": self.journal_kept,
            "drift": self.drift,
            "test_command": self.test_command,
            "test_output_tail": self.test_output_tail,
        }


def is_ignored(rel: PurePosixPath) -> bool:
    return (any(part in IGNORED_PARTS for part in rel.parts)
            or rel.suffix in IGNORED_SUFFIXES)


def unsafe_path_reason(name: str) -> str | None:
    """Return why an archive/member path is unsafe, or None if it is safe.

    Windows rules are applied on every host: a name Linux accepts but
    Win32 normalizes or redirects (``CON.txt``, ``file.txt:stream`` ADS,
    ``name.`` / ``name `` trailing dot/space, ``C:evil`` drive-relative)
    would extract to a different file -- or a device -- on Windows, so it
    is rejected here before extraction anywhere.
    """
    if not name or name.endswith("/"):
        return "empty or directory entry"
    if "\\" in name:
        return "backslash separator"
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in name):
        return "control character in name"
    if name.startswith("//"):
        return "UNC path"
    if name.startswith("/"):
        return "absolute path"
    # Split the raw name: PurePosixPath would silently normalize away
    # "." and empty ("//") components that must be rejected, not repaired.
    parts = name.split("/")
    for part in parts:
        if part in ("", ".", ".."):
            return "path traversal or empty component"
        if len(part) > 255:
            return "component longer than 255 characters"
        illegal = WINDOWS_ILLEGAL_CHARS.intersection(part)
        if illegal:
            # Covers "C:/x" and "C:x" (drive), "file.txt:ads" (alternate
            # data stream) and < > " | ? * in one rule.
            return f"Windows-illegal character {sorted(illegal)[0]!r} in name"
        if part.endswith((".", " ")):
            return "component ends with dot or space (Win32 strips it)"
        stem = part.split(".", 1)[0].upper()
        if stem in WINDOWS_RESERVED_NAMES:
            return f"Windows reserved device name {part!r}"
    return None


def under_allowed(rel: str, prefixes: list[str]) -> bool:
    return any(rel == p.rstrip("/") or rel.startswith(p if p.endswith("/") else p + "/")
               for p in prefixes)


# --------------------------------------------------------------------------
# manifest generation / packing
# --------------------------------------------------------------------------

def collect_files(root: Path) -> list[PurePosixPath]:
    out = []
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"symlink in lane directory: {path}")
        if not path.is_file():
            continue
        rel = PurePosixPath(path.relative_to(root).as_posix())
        if rel.as_posix() == MANIFEST_NAME or is_ignored(rel):
            continue
        out.append(rel)
    return out


def build_manifest(root: Path, lane: str, owner: str, reviewer: str,
                   allowed_prefixes: list[str],
                   test_command: list[str] | None) -> dict:
    files = []
    for rel in collect_files(root):
        path = root / rel
        if not under_allowed(rel.as_posix(), allowed_prefixes):
            raise ValueError(
                f"{rel} is outside allowed prefixes {allowed_prefixes}")
        files.append({"path": rel.as_posix(),
                      "sha256": sha256_file(path),
                      "bytes": path.stat().st_size})
    manifest = {
        "lane": lane,
        "owner": owner,
        "reviewer": reviewer,
        "allowed_prefixes": allowed_prefixes,
        "files": files,
    }
    if test_command:
        manifest["test_command"] = test_command
    return manifest


def pack(root: Path, zip_path: Path) -> list[str]:
    """Deterministic ZIP: sorted names, fixed timestamp, deflate."""
    manifest_path = root / MANIFEST_NAME
    if not manifest_path.is_file():
        raise ValueError(f"{manifest_path} missing; run the manifest command first")
    names = [MANIFEST_NAME] + [rel.as_posix() for rel in collect_files(root)]
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in names:
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, (root / name).read_bytes())
    return names


# --------------------------------------------------------------------------
# staging
# --------------------------------------------------------------------------

def stage_zip(zip_path: Path, staging: Path, report: Report) -> bool:
    try:
        zf = zipfile.ZipFile(zip_path)
    except (zipfile.BadZipFile, OSError) as exc:
        report.add("archive_safety", FAIL, f"cannot open zip: {exc}")
        return False
    problems: list[str] = []
    seen: set[str] = set()
    total = 0
    infos = []
    for info in zf.infolist():
        name = info.filename
        if name.endswith("/"):
            continue
        reason = unsafe_path_reason(name)
        if reason:
            problems.append(f"{name!r}: {reason}")
            continue
        if name in seen:
            problems.append(f"{name!r}: duplicate entry")
            continue
        seen.add(name)
        mode = (info.external_attr >> 16) & 0o170000
        if mode == 0o120000:
            problems.append(f"{name!r}: symlink entry")
            continue
        if info.file_size > MAX_ENTRY_BYTES:
            problems.append(f"{name!r}: {info.file_size} bytes exceeds per-file limit")
            continue
        if info.compress_size and info.file_size / max(info.compress_size, 1) > MAX_RATIO \
                and info.file_size > 1024 * 1024:
            problems.append(f"{name!r}: suspicious compression ratio (zip bomb guard)")
            continue
        total += info.file_size
        infos.append(info)
    if total > MAX_TOTAL_BYTES:
        problems.append(f"unpacked total {total} exceeds limit {MAX_TOTAL_BYTES}")
    if problems:
        report.add("archive_safety", FAIL, "; ".join(problems))
        return False
    for info in infos:
        dest = staging / info.filename
        dest.parent.mkdir(parents=True, exist_ok=True)
        with zf.open(info) as src, dest.open("wb") as dst:
            shutil.copyfileobj(src, dst)
    report.add("archive_safety", PASS,
               f"{len(infos)} entries, {total} bytes unpacked into staging")
    return True


def stage_dir(src_dir: Path, staging: Path, report: Report) -> bool:
    problems = []
    count = 0
    for path in sorted(src_dir.rglob("*")):
        rel = PurePosixPath(path.relative_to(src_dir).as_posix())
        if is_ignored(rel):
            continue
        if path.is_symlink():
            problems.append(f"{rel}: symlink")
            continue
        if not path.is_file():
            continue
        reason = unsafe_path_reason(rel.as_posix())
        if reason:
            problems.append(f"{rel}: {reason}")
            continue
        dest = staging / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest)
        count += 1
    if problems:
        report.add("archive_safety", FAIL, "; ".join(problems))
        return False
    report.add("archive_safety", PASS, f"{count} files copied into staging")
    return True


# --------------------------------------------------------------------------
# manifest / hash / path verification
# --------------------------------------------------------------------------

def verify_manifest(staging: Path, report: Report) -> dict | None:
    manifest_path = staging / MANIFEST_NAME
    if not manifest_path.is_file():
        report.add("manifest", FAIL, f"{MANIFEST_NAME} missing at delivery root")
        return None
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (ValueError, UnicodeDecodeError) as exc:
        report.add("manifest", FAIL, f"manifest is not valid JSON: {exc}")
        return None
    problems = []
    for key in ("lane", "owner", "allowed_prefixes", "files"):
        if key not in manifest:
            problems.append(f"missing key {key!r}")
    prefixes = manifest.get("allowed_prefixes")
    if not isinstance(prefixes, list) or not prefixes \
            or not all(isinstance(p, str) and p for p in prefixes):
        problems.append("allowed_prefixes must be a non-empty list of strings")
    files = manifest.get("files")
    if not isinstance(files, list) or not files:
        problems.append("files must be a non-empty list")
        files = []
    listed: dict[str, dict] = {}
    for entry in files:
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str) \
                or not isinstance(entry.get("sha256"), str):
            problems.append(f"malformed file entry: {entry!r}")
            continue
        if entry["path"] in listed:
            problems.append(f"duplicate manifest entry {entry['path']!r}")
        listed[entry["path"]] = entry
    tc = manifest.get("test_command")
    if tc is not None and not (isinstance(tc, list) and tc
                               and all(isinstance(x, str) and x for x in tc)):
        problems.append("test_command must be a non-empty argv list of strings")
    if problems:
        report.add("manifest", FAIL, "; ".join(problems))
        return None
    report.lane = str(manifest.get("lane", ""))
    report.add("manifest", PASS,
               f"lane {manifest['lane']} owner {manifest['owner']} "
               f"reviewer {manifest.get('reviewer', '?')} "
               f"{len(listed)} files, prefixes {prefixes}")
    manifest["_listed"] = listed
    return manifest


def verify_paths_and_hashes(staging: Path, manifest: dict, report: Report) -> bool:
    prefixes = manifest["allowed_prefixes"]
    listed: dict[str, dict] = manifest["_listed"]
    path_problems, hash_problems = [], []
    for rel in listed:
        reason = unsafe_path_reason(rel)
        if reason:
            path_problems.append(f"{rel!r}: {reason}")
        elif rel == MANIFEST_NAME:
            path_problems.append("manifest.json must not list itself")
        elif not under_allowed(rel, prefixes):
            path_problems.append(f"{rel!r}: outside allowed prefixes {prefixes}")
    actual = {rel.as_posix() for rel in collect_files(staging)}
    for rel in sorted(actual - set(listed)):
        hash_problems.append(f"unlisted file present: {rel}")
    for rel, entry in sorted(listed.items()):
        path = staging / rel
        if not path.is_file():
            hash_problems.append(f"listed file missing: {rel}")
            continue
        if "bytes" in entry and entry["bytes"] != path.stat().st_size:
            hash_problems.append(
                f"{rel}: size {path.stat().st_size} != manifest {entry['bytes']}")
        digest = sha256_file(path)
        if digest != entry["sha256"].lower():
            hash_problems.append(f"{rel}: sha256 {digest[:12]}… != manifest "
                                 f"{entry['sha256'][:12]}…")
    report.add("paths_allowed", FAIL if path_problems else PASS,
               "; ".join(path_problems) or
               f"all {len(listed)} paths inside {prefixes}")
    report.add("hashes_match", FAIL if hash_problems else PASS,
               "; ".join(hash_problems) or
               f"all {len(listed)} files present, listed and hash-identical")
    return not path_problems and not hash_problems


# --------------------------------------------------------------------------
# test discovery + run
# --------------------------------------------------------------------------

def _discovery_candidates(staging: Path, filename: str) -> list[Path]:
    """Files named ``filename`` outside generated/vendor trees, shallowest
    package first (a workspace root beats a nested member; ties break by
    path so discovery is deterministic)."""
    found = []
    for path in staging.rglob(filename):
        rel = path.relative_to(staging)
        if any(part in DISCOVERY_IGNORED_PARTS for part in rel.parts):
            continue
        if path.is_file() and not path.is_symlink():
            found.append(rel)
    return sorted(found, key=lambda rel: (len(rel.parts), rel.as_posix()))


def discover_test_plan(staging: Path,
                       manifest: dict) -> tuple[list[str], str] | None:
    """Return (argv, cwd-relative-to-staging) for the lane's tests, or None.

    Order is the documented one: manifest ``test_command``, Python
    unittest, cargo, npm, flutter. Every discovered command is offline:
    the gate never lets a test run reach the network to fetch a toolchain
    dependency the delivery did not carry.
    """
    if manifest.get("test_command"):
        return list(manifest["test_command"]), "."
    test_dirs = sorted(
        {p.parent.relative_to(staging)
         for p in staging.rglob("test_*.py")
         if not any(part in DISCOVERY_IGNORED_PARTS
                    for part in p.relative_to(staging).parts)},
        key=lambda rel: (len(rel.parts), rel.as_posix()))
    if test_dirs:
        # No -t: lane test dirs are not necessarily importable packages.
        # Test modules that import lane code adjust sys.path themselves
        # (see this lane's own tests), or the manifest declares an exact
        # test_command.
        return ([sys.executable, "-m", "unittest", "discover",
                 "-s", test_dirs[0].as_posix(), "-v"], ".")
    cargo_tomls = _discovery_candidates(staging, "Cargo.toml")
    if cargo_tomls:
        return (["cargo", "test", "--offline", "--manifest-path",
                 cargo_tomls[0].as_posix()], ".")
    for pkg_rel in _discovery_candidates(staging, "package.json"):
        try:
            data = json.loads((staging / pkg_rel).read_text(encoding="utf-8"))
        except (ValueError, UnicodeDecodeError, OSError):
            continue  # a broken package.json is not a test suite; keep looking
        if not isinstance(data, dict):
            continue
        scripts = data.get("scripts")
        test_script = scripts.get("test") if isinstance(scripts, dict) else None
        if not isinstance(test_script, str) or not test_script.strip():
            continue
        if test_script.strip() == NPM_PLACEHOLDER_TEST:
            continue  # npm-init's "no test specified" stub == no tests
        prefix = pkg_rel.parent.as_posix()
        return ["npm", "--offline", "test", "--prefix", prefix], "."
    for pubspec_rel in _discovery_candidates(staging, "pubspec.yaml"):
        package_dir = staging / pubspec_rel.parent
        try:
            pubspec = (staging / pubspec_rel).read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        if "flutter" not in pubspec:
            continue  # a pure-Dart package: `flutter test` is not its runner
        test_roots = [name for name in ("test", "integration_test")
                      if any((package_dir / name).rglob("*_test.dart"))]
        if not test_roots:
            continue  # no tests delivered: NOT_RUN, not a flutter failure
        command = ["flutter", "test", "--no-pub"]
        if test_roots != ["test"]:
            command += test_roots
        # flutter resolves its package from the working directory, so a
        # nested app/ package must run there, not at the staging root.
        return command, pubspec_rel.parent.as_posix()
    return None


def discover_test_command(staging: Path, manifest: dict) -> list[str] | None:
    """Argv half of discover_test_plan (kept for existing callers)."""
    plan = discover_test_plan(staging, manifest)
    return plan[0] if plan else None


def resolve_runner(command: list[str], *, platform: str | None = None,
                   which=shutil.which,
                   comspec: str | None = None) -> list[str] | None:
    """Resolve argv[0] to something subprocess can actually start, or None.

    POSIX: the ``which`` result (or an existing explicit path).
    Windows: ``.exe``/``.com`` run directly, but the ``.bat``/``.cmd``
    shims npm and flutter ship cannot be started by CreateProcess; they
    go through ``%COMSPEC% /d /s /c`` with list2cmdline-quoted argv.
    cmd.exe still expands ``%VAR%`` inside quotes and cannot carry a
    literal ``"`` or newline safely, so such argv is refused (None ->
    NOT_RUN) rather than reinterpreted. A ``.ps1``-only shim is likewise
    refused: silently picking a shell is not the gate's call.
    """
    if not command:
        return None
    platform = sys.platform if platform is None else platform
    exe = command[0]
    resolved = which(exe)
    if resolved is None and Path(exe).exists():
        resolved = exe
    if resolved is None:
        return None
    if platform.startswith("win"):
        lower = resolved.lower()
        if lower.endswith((".bat", ".cmd")):
            if any(any(ch in arg for ch in '%"\r\n') for arg in command):
                return None
            shell = comspec or os.environ.get("COMSPEC") or "cmd.exe"
            return [shell, "/d", "/s", "/c",
                    subprocess.list2cmdline([resolved, *command[1:]])]
        if lower.endswith(".ps1"):
            return None
    return [resolved, *command[1:]]


def run_tests(staging: Path, manifest: dict, report: Report,
              timeout: int, enabled: bool) -> None:
    if not enabled:
        report.add("tests", NOT_RUN, "test run disabled by --no-tests")
        return
    plan = discover_test_plan(staging, manifest)
    if plan is None:
        report.add("tests", NOT_RUN,
                   "no test command in manifest and no discoverable test suite "
                   "(python unittest / cargo / npm / flutter)")
        return
    command, cwd_rel = plan
    report.test_command = command
    resolved = resolve_runner(command)
    if resolved is None:
        report.add("tests", NOT_RUN,
                   f"runner not available or not safely startable: {command[0]}")
        return
    env = dict(os.environ, CI="1", PYTHONDONTWRITEBYTECODE="1")
    try:
        proc = subprocess.run(resolved, cwd=staging / cwd_rel, env=env,
                              shell=False, capture_output=True, text=True,
                              timeout=timeout)
    except subprocess.TimeoutExpired:
        report.add("tests", FAIL, f"timed out after {timeout}s: {command}")
        return
    except OSError as exc:
        report.add("tests", NOT_RUN, f"runner could not start: {exc}")
        return
    output = (proc.stdout or "") + (proc.stderr or "")
    report.test_output_tail = output[-4000:]
    where = "" if cwd_rel == "." else f" (cwd {cwd_rel})"
    if proc.returncode == 0:
        report.add("tests", PASS, f"{' '.join(command)}{where} -> exit 0")
    else:
        report.add("tests", FAIL,
                   f"{' '.join(command)}{where} -> exit {proc.returncode}; "
                   f"output tail in report.test_output_tail")


# --------------------------------------------------------------------------
# apply
# --------------------------------------------------------------------------

class _ApplyAborted(Exception):
    """Apply stopped before any target write (journal/disk/pending)."""

    def __init__(self, message: str, journal_kept: str | None = None):
        super().__init__(message)
        self.journal_kept = journal_kept


class _ConcurrentModification(Exception):
    """A destination changed between preflight and its write."""


def _fsync_dir(path: Path) -> None:
    """Best-effort directory fsync (POSIX). On platforms where a
    directory cannot be opened/fsynced this is a no-op and durability
    rests on the file fsyncs; real Windows behaviour is NOT_TESTED."""
    try:
        fd = os.open(path, os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(fd)
    except OSError:
        pass
    finally:
        os.close(fd)


def _write_atomic(src: Path, dest: Path) -> None:
    """Copy src onto dest via a temp file in dest's directory + replace,
    fsyncing the temp file before the replace and the directory after,
    so dest is never a half-written file and the write is durable."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=dest.parent, prefix=".gate-")
    try:
        with os.fdopen(fd, "wb") as out, src.open("rb") as fh:
            shutil.copyfileobj(fh, out)
            out.flush()
            os.fsync(out.fileno())
        os.replace(tmp_name, dest)
        _fsync_dir(dest.parent)
    except BaseException:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def _atomic_write_json(path: Path, data: dict) -> None:
    """Write JSON durably: temp file in the same directory, fsync,
    atomic replace, directory fsync. A crash leaves the old or the new
    journal, never a torn one."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=path.parent, prefix=".gate-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as out:
            out.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
            out.flush()
            os.fsync(out.fileno())
        os.replace(tmp_name, path)
        _fsync_dir(path.parent)
    except BaseException:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def _snapshot_file(src: Path, dest: Path) -> None:
    """Snapshot one pre-apply file into the journal backup. Separate
    function so tests can inject a backup disk-full (ENOSPC) here."""
    _write_atomic(src, dest)


def _dest_state(dest: Path) -> dict:
    """Current state of one destination, for concurrent-change checks."""
    if dest.is_symlink():
        return {"exists": True, "kind": "symlink",
                "sha256": None, "bytes": None}
    if dest.is_file():
        return {"exists": True, "kind": "file",
                "sha256": sha256_file(dest), "bytes": dest.stat().st_size}
    if dest.exists():
        return {"exists": True, "kind": "other",
                "sha256": None, "bytes": None}
    return {"exists": False, "kind": "missing",
            "sha256": None, "bytes": None}


def _describe_state(state: dict) -> str:
    if state["kind"] == "file":
        return f"file sha256 {state['sha256'][:12]}..."
    return state["kind"]


def _ancestor_problem(target: Path, rel: str) -> str | None:
    ancestor = target
    for part in PurePosixPath(rel).parts[:-1]:
        ancestor = ancestor / part
        if ancestor.is_symlink() or (ancestor.exists()
                                     and not ancestor.is_dir()):
            return (f"{rel}: ancestor {ancestor.relative_to(target)} "
                    f"exists and is not a directory")
    return None


def _check_unchanged(target: Path, entry: dict) -> None:
    """Raise _ConcurrentModification if entry's destination (or an
    ancestor) no longer matches the state captured at preflight."""
    rel = entry["rel"]
    problem = _ancestor_problem(target, rel)
    if problem:
        raise _ConcurrentModification(
            f"concurrent modification detected before writing "
            f"{problem}; refusing to write through it")
    state = _dest_state(target / rel)
    pre = entry["pre"]
    if (state["exists"] != pre["exists"] or state["kind"] != pre["kind"]
            or state["sha256"] != pre["sha256"]):
        raise _ConcurrentModification(
            f"concurrent modification detected before writing {rel}: "
            f"target changed since preflight "
            f"(was {_describe_state(pre)}, now {_describe_state(state)}); "
            f"refusing to overwrite someone else's change")


def _destination_conflicts(listed: dict, target: Path,
                           force_overwrite: bool) -> list[str]:
    """Preflight every destination (and its ancestor directories) before
    any write: symlink / non-file destinations, an ancestor that is a
    file or symlink, and existing different content without force."""
    conflicts = []
    for rel in sorted(listed):
        if rel == JOURNAL_DIR_NAME or rel.startswith(JOURNAL_DIR_NAME + "/"):
            conflicts.append(
                f"{rel}: destination is inside the recovery journal "
                f"directory {JOURNAL_DIR_NAME}/")
            continue
        dest = target / rel
        ancestor = target
        blocked = False
        for part in PurePosixPath(rel).parts[:-1]:
            ancestor = ancestor / part
            if ancestor.is_symlink() or (ancestor.exists()
                                         and not ancestor.is_dir()):
                conflicts.append(
                    f"{rel}: ancestor {ancestor.relative_to(target)} "
                    f"exists and is not a directory")
                blocked = True
                break
        if blocked:
            continue
        if dest.is_symlink():
            conflicts.append(f"{rel}: destination is a symlink")
        elif dest.is_file() and sha256_file(dest) != listed[rel]["sha256"].lower() \
                and not force_overwrite:
            conflicts.append(f"{rel}: exists with different content "
                             f"(use --force-overwrite to replace)")
        elif dest.exists() and not dest.is_file():
            conflicts.append(f"{rel}: destination exists and is not a file")
    return conflicts



def _journal_root(target: Path) -> Path:
    return target / JOURNAL_DIR_NAME


def _pending_journal_entries(target: Path) -> list[Path]:
    root = _journal_root(target)
    if root.is_symlink() or (root.exists() and not root.is_dir()):
        return [root]
    if not root.is_dir():
        return []
    return sorted(root.iterdir())


def _cleanup_journal(target: Path, tx_dir: Path,
                     target_created: bool = False) -> list[str]:
    """Remove one transaction journal, then the journal root and (only
    if now empty) a target directory this apply created. Returns
    cleanup errors; a non-empty root/target is kept silently because
    it holds other content."""
    errors = []
    if tx_dir.is_symlink() or tx_dir.exists():
        try:
            shutil.rmtree(tx_dir)
        except OSError as exc:
            errors.append(f"{tx_dir}: {exc}")
    try:
        _journal_root(target).rmdir()
    except OSError:
        pass
    if target.is_dir():
        _fsync_dir(target)
    if target_created:
        try:
            target.rmdir()   # only succeeds while still empty
        except OSError:
            pass
    return errors


def _prepare_journal(target: Path, entries: list[dict],
                     created_dirs: list[str],
                     target_created: bool) -> tuple[Path, dict]:
    """Write the durable recovery journal + backup snapshot before any
    target write. Raises _ApplyAborted (nothing written) on free-space
    shortage, backup/journal failure (ENOSPC included), or a concurrent
    change spotted while snapshotting.

    Journal state machine: "preparing" is fsynced before the first
    backup copy, "prepared" after every backup is verified, so a crash
    in "preparing" provably happened before any target write."""
    backup_bytes = sum(e["pre"]["bytes"] or 0 for e in entries
                       if e["pre"]["exists"])
    max_new = max((e["new_bytes"] for e in entries), default=0)
    needed = backup_bytes + max_new + 4096 + 1024 * len(entries)
    usage_path = target
    while not usage_path.exists() and usage_path.parent != usage_path:
        usage_path = usage_path.parent
    try:
        free = shutil.disk_usage(usage_path).free
    except OSError:
        free = None
    if free is not None and free < needed:
        raise _ApplyAborted(
            f"insufficient free space for durable backup journal: need "
            f"at least {needed} bytes (backup snapshot {backup_bytes} + "
            f"largest file {max_new} + journal), only {free} free at "
            f"{usage_path}; nothing written (fail-safe)")
    txid = uuid.uuid4().hex[:16]
    tx_dir = _journal_root(target) / txid
    journal = {
        "version": 1,
        "txid": txid,
        "state": "preparing",
        "target_created": target_created,
        "created_dirs": created_dirs,
        "applied": [],
        "entries": [{
            "path": e["rel"],
            "existed": e["pre"]["exists"],
            "pre_sha256": e["pre"]["sha256"],
            "pre_bytes": e["pre"]["bytes"],
            "new_sha256": e["new_sha256"],
            "new_bytes": e["new_bytes"],
        } for e in entries],
    }
    try:
        target.mkdir(parents=True, exist_ok=True)
        _journal_root(target).mkdir(exist_ok=True)
        tx_dir.mkdir()
        _atomic_write_json(tx_dir / "journal.json", journal)
        _fsync_dir(_journal_root(target))
        _fsync_dir(target)
        for entry in entries:
            if not entry["pre"]["exists"]:
                continue
            _check_unchanged(target, entry)
            backup = tx_dir / "backup" / entry["rel"]
            _snapshot_file(target / entry["rel"], backup)
            if sha256_file(backup) != entry["pre"]["sha256"]:
                raise OSError(
                    f"backup snapshot hash mismatch for {entry['rel']}")
            _check_unchanged(target, entry)
        journal["state"] = "prepared"
        _atomic_write_json(tx_dir / "journal.json", journal)
    except _ConcurrentModification as exc:
        errors = _cleanup_journal(target, tx_dir, target_created)
        message = f"{exc}; nothing written"
        kept = None
        if errors:
            kept = str(tx_dir)
            message += (f"; journal cleanup failed, journal kept at "
                        f"{tx_dir}: {'; '.join(errors)}")
        raise _ApplyAborted(message, journal_kept=kept) from exc
    except OSError as exc:
        errors = _cleanup_journal(target, tx_dir, target_created)
        if exc.errno == errno.ENOSPC:
            message = (f"disk full while writing backup journal "
                       f"snapshot ({exc}); fail-safe abort before the "
                       f"first target write, nothing written")
        else:
            message = (f"backup journal preparation failed ({exc}); "
                       f"nothing written")
        kept = None
        if errors:
            kept = str(tx_dir)
            message += (f"; journal cleanup failed, journal kept at "
                        f"{tx_dir}: {'; '.join(errors)}")
        raise _ApplyAborted(message, journal_kept=kept) from exc
    return tx_dir, journal


def _rollback_entries(target: Path, tx_dir: Path,
                      journal_entries: list[dict],
                      created_dirs: list[str],
                      only_paths: set[str] | None = None
                      ) -> tuple[list[str], list[str], list[str]]:
    """Undo applied files using the journal backup. Returns
    (errors, restored, removed).

    Hash-guarded: an overwritten file is restored only while its
    current hash is the applied hash (already-original is a no-op),
    and a created file is removed only while it still holds the
    applied content. Anything else was changed concurrently, is left
    untouched, and is reported as an error so the journal is kept.
    ``only_paths`` limits an in-process rollback to files this process
    actually wrote; recovery passes None (a killed process cannot say
    how far it got, and the hash guards make the full scan safe)."""
    errors: list[str] = []
    restored: list[str] = []
    removed: list[str] = []
    for entry in reversed(journal_entries):
        rel = entry["path"]
        if only_paths is not None and rel not in only_paths:
            continue
        dest = target / rel
        state = _dest_state(dest)
        try:
            if entry["existed"]:
                if state["kind"] == "file" \
                        and state["sha256"] == entry["pre_sha256"]:
                    continue    # never overwritten / already restored
                if state["kind"] == "file" \
                        and state["sha256"] == entry["new_sha256"]:
                    backup = tx_dir / "backup" / rel
                    if not backup.is_file() \
                            or sha256_file(backup) != entry["pre_sha256"]:
                        errors.append(
                            f"{rel}: backup snapshot missing or hash "
                            f"mismatch, cannot restore")
                        continue
                    _write_atomic(backup, dest)
                    if sha256_file(dest) != entry["pre_sha256"]:
                        errors.append(
                            f"{rel}: restored content hash mismatch")
                        continue
                    restored.append(rel)
                else:
                    errors.append(
                        f"{rel}: current content "
                        f"({_describe_state(state)}) matches neither the "
                        f"pre-apply nor the applied hash (concurrent "
                        f"modification?); left untouched")
            else:
                if not state["exists"]:
                    continue    # never created / already removed
                if state["kind"] == "file" \
                        and state["sha256"] == entry["new_sha256"]:
                    dest.unlink()
                    _fsync_dir(dest.parent)
                    removed.append(rel)
                else:
                    errors.append(
                        f"{rel}: created by the apply but since changed "
                        f"({_describe_state(state)}); left untouched")
        except OSError as exc:
            errors.append(f"{rel}: {exc}")
    for rel_dir in sorted(created_dirs,
                          key=lambda r: len(PurePosixPath(r).parts),
                          reverse=True):
        try:
            (target / rel_dir).rmdir()   # only while still empty
        except OSError:
            pass    # non-empty (concurrent/pre-existing content): keep
    return errors, restored, removed


def _journaled_apply(plan: list[tuple[str, Path, str]], target: Path,
                     write_hook=None) -> dict:
    """Apply ``plan`` [(rel, src, new_sha256)] in order under a durable
    recovery journal. Result keys: written, error, rolled_back,
    rollback_errors, journal_kept, journal_cleanup_errors,
    aborted_before_write.

    ``write_hook(rel, index)`` is called before each file write (tests
    inject failures, concurrent changes, and a real SIGKILL with it);
    it is not exposed on the CLI."""
    result = {"written": [], "error": None, "rolled_back": False,
              "rollback_errors": [], "journal_kept": None,
              "journal_cleanup_errors": [],
              "aborted_before_write": False}
    pending = _pending_journal_entries(target)
    if pending:
        result["error"] = (
            f"pending recovery journal at {_journal_root(target)} from "
            f"an interrupted apply; run `integration_gate.py recover "
            f"{target}` first; nothing written")
        result["journal_kept"] = str(_journal_root(target))
        result["aborted_before_write"] = True
        return result
    if _journal_root(target).is_dir():
        try:
            _journal_root(target).rmdir()   # empty leftover
        except OSError:
            pass
    target_created = not target.exists()
    entries = []
    created: set[str] = set()
    for rel, src, new_sha256 in plan:
        entries.append({
            "rel": rel, "src": src, "new_sha256": new_sha256.lower(),
            "new_bytes": src.stat().st_size if src.is_file() else 0,
            "pre": _dest_state(target / rel),
        })
        ancestor = target
        for part in PurePosixPath(rel).parts[:-1]:
            ancestor = ancestor / part
            if not ancestor.exists():
                created.add(ancestor.relative_to(target).as_posix())
    created_dirs = sorted(created)
    try:
        tx_dir, journal = _prepare_journal(target, entries, created_dirs,
                                           target_created)
    except _ApplyAborted as exc:
        result["error"] = str(exc)
        result["journal_kept"] = exc.journal_kept
        result["aborted_before_write"] = True
        return result
    written: list[str] = []
    current: dict | None = None
    try:
        # Batch re-check: nothing may have changed while the journal
        # and backups were being written.
        for entry in entries:
            _check_unchanged(target, entry)
        journal["state"] = "applying"
        _atomic_write_json(tx_dir / "journal.json", journal)
        for index, entry in enumerate(entries):
            current = entry
            if write_hook is not None:
                write_hook(entry["rel"], index)
            _check_unchanged(target, entry)
            _write_atomic(entry["src"], target / entry["rel"])
            if sha256_file(target / entry["rel"]) != entry["new_sha256"]:
                raise OSError(
                    f"post-write hash mismatch: {entry['rel']} "
                    f"(concurrent modification?)")
            written.append(entry["rel"])
            journal["applied"] = list(written)
            _atomic_write_json(tx_dir / "journal.json", journal)
        current = None
        for entry in entries:
            if sha256_file(target / entry["rel"]) != entry["new_sha256"]:
                raise OSError(
                    f"post-apply hash mismatch: {entry['rel']} "
                    f"(concurrent modification?)")
        journal["state"] = "committed"
        _atomic_write_json(tx_dir / "journal.json", journal)
    except BaseException as exc:
        rollback_paths = set(written)
        if current is not None and current["rel"] not in rollback_paths:
            # A write that replaced the file but then failed (e.g. the
            # directory fsync) still counts as ours to undo; a file a
            # concurrent actor changed to third content does not.
            state = _dest_state(target / current["rel"])
            if state["kind"] == "file" \
                    and state["sha256"] == current["new_sha256"] \
                    and current["pre"]["sha256"] != current["new_sha256"]:
                rollback_paths.add(current["rel"])
        errors: list[str] = []
        if rollback_paths:
            errors, _, _ = _rollback_entries(
                target, tx_dir, journal["entries"], created_dirs,
                only_paths=rollback_paths)
            result["rolled_back"] = True
        if errors:
            result["rollback_errors"] = errors
            result["journal_kept"] = str(tx_dir)
            journal["state"] = "rollback_failed"
            try:
                _atomic_write_json(tx_dir / "journal.json", journal)
            except OSError:
                pass
        else:
            cleanup_errors = _cleanup_journal(target, tx_dir,
                                              target_created)
            if cleanup_errors:
                result["journal_cleanup_errors"] = cleanup_errors
                result["journal_kept"] = str(tx_dir)
        if written or rollback_paths:
            outcome = (f"rolled back {len(rollback_paths)} file(s), "
                       f"tree restored to its pre-apply state")
        else:
            outcome = "nothing written"
        if isinstance(exc, _ConcurrentModification):
            result["error"] = f"{exc}; apply aborted, {outcome}"
        elif isinstance(exc, OSError) and exc.errno == errno.ENOSPC:
            result["error"] = f"disk full during apply ({exc}); {outcome}"
        else:
            result["error"] = f"apply failed ({exc}); {outcome}"
        if not isinstance(exc, Exception):
            raise
        return result
    cleanup_errors = _cleanup_journal(target, tx_dir, False)
    result["written"] = written
    if cleanup_errors:
        result["journal_cleanup_errors"] = cleanup_errors
        result["journal_kept"] = str(tx_dir)
    return result


def _apply_result_checks(report, result: dict, target: Path,
                         success_detail: str) -> None:
    """Record a _journaled_apply result on a Report/MultiReport."""
    report.journal_kept = result["journal_kept"]
    if result["error"]:
        report.applied = []
        report.add("apply", FAIL, result["error"])
        if result["rollback_errors"]:
            report.add(
                "rollback", FAIL,
                "could not restore: "
                + "; ".join(result["rollback_errors"])
                + (f"; recovery journal kept at "
                   f"{result['journal_kept']} -- resolve the named "
                   f"paths, then run `integration_gate.py recover "
                   f"{target}`" if result["journal_kept"] else ""))
        elif result["journal_cleanup_errors"]:
            report.add(
                "recovery_journal", FAIL,
                "journal cleanup failed: "
                + "; ".join(result["journal_cleanup_errors"])
                + f"; run `integration_gate.py recover {target}`")
        return
    report.applied = result["written"]
    if result["journal_cleanup_errors"]:
        report.add("apply", PASS,
                   success_detail + "; but journal cleanup failed")
        report.add(
            "recovery_journal", FAIL,
            "apply committed but journal cleanup failed: "
            + "; ".join(result["journal_cleanup_errors"])
            + f"; run `integration_gate.py recover {target}` to clean "
              f"the committed journal")
    else:
        report.add("apply", PASS, success_detail)


def apply_files(staging: Path, manifest: dict, target: Path, report: Report,
                force_overwrite: bool, write_hook=None) -> None:
    listed = manifest["_listed"]
    conflicts = _destination_conflicts(listed, target, force_overwrite)
    if conflicts:
        report.add("apply", FAIL,
                   "preflight blocked apply, nothing written: "
                   + "; ".join(conflicts))
        return
    plan = [(rel, staging / rel, listed[rel]["sha256"])
            for rel in sorted(listed)]
    result = _journaled_apply(plan, target, write_hook)
    _apply_result_checks(
        report, result, target,
        f"{len(result['written'])} files applied into {target} "
        f"(durable recovery journal written before apply, removed "
        f"after commit)")


# --------------------------------------------------------------------------
# recovery of an interrupted apply (slice 4)
# --------------------------------------------------------------------------

def _validate_journal(data) -> list[str]:
    """Schema/path validation for a journal read back from disk. The
    backup location is always derived as <tx>/backup/<path>, never
    taken from the journal, so a tampered journal cannot point the
    restore outside the journal directory."""
    problems = []
    if not isinstance(data, dict):
        return ["journal is not a JSON object"]
    if data.get("version") != 1:
        problems.append(f"unsupported journal version {data.get('version')!r}")
    if data.get("state") not in ("preparing", "prepared", "applying",
                                 "committed", "rollback_failed"):
        problems.append(f"unknown journal state {data.get('state')!r}")
    if not isinstance(data.get("target_created"), bool):
        problems.append("target_created is not a boolean")
    created = data.get("created_dirs")
    if not isinstance(created, list) or not all(
            isinstance(d, str) and not unsafe_path_reason(d)
            and d != JOURNAL_DIR_NAME
            and not d.startswith(JOURNAL_DIR_NAME + "/")
            for d in created):
        problems.append("created_dirs is not a list of safe relative dirs")
    entries = data.get("entries")
    if not isinstance(entries, list):
        problems.append("entries is not a list")
        return problems
    seen = set()
    for entry in entries:
        if not isinstance(entry, dict):
            problems.append(f"malformed journal entry {entry!r}")
            continue
        rel = entry.get("path")
        if not isinstance(rel, str) or unsafe_path_reason(rel) \
                or rel == JOURNAL_DIR_NAME \
                or rel.startswith(JOURNAL_DIR_NAME + "/"):
            problems.append(f"unsafe journal entry path {rel!r}")
            continue
        if rel in seen:
            problems.append(f"duplicate journal entry {rel!r}")
        seen.add(rel)
        if not isinstance(entry.get("existed"), bool):
            problems.append(f"{rel}: existed is not a boolean")
        for key in ("pre_sha256", "new_sha256"):
            value = entry.get(key)
            if value is not None and not (
                    isinstance(value, str) and len(value) == 64
                    and all(c in "0123456789abcdef" for c in value.lower())):
                problems.append(f"{rel}: {key} is not a sha256 hex digest")
        if entry.get("existed") and not entry.get("pre_sha256"):
            problems.append(f"{rel}: existed entry without pre_sha256")
        if not entry.get("new_sha256"):
            problems.append(f"{rel}: entry without new_sha256")
    return problems


def recover(target: Path) -> Report:
    """Roll back (or clean) any pending recovery journal in ``target``.

    PASS: every pending journal was rolled back or cleaned.
    FAIL: a journal is corrupt, or a path was changed concurrently and
    left untouched -- the journal is kept and named.
    NOT_RUN: no pending journal, nothing to recover."""
    report = Report(source=str(target), lane="recover")
    root = _journal_root(target)
    if root.is_symlink() or (root.exists() and not root.is_dir()):
        report.add("recovery", FAIL,
                   f"recovery journal path {root} exists and is not a "
                   f"directory; left untouched")
        report.journal_kept = str(root)
        return report
    pending = _pending_journal_entries(target)
    if not pending:
        if root.is_dir():
            try:
                root.rmdir()
            except OSError:
                pass
        report.add("recovery", NOT_RUN,
                   f"no pending recovery journal under {root}; "
                   f"nothing to recover")
        return report
    recovered: list[str] = []
    problems: list[str] = []
    notes: list[str] = []
    kept: list[Path] = []
    target_created_any = False
    for tx_dir in pending:
        if tx_dir.is_symlink() or not tx_dir.is_dir():
            problems.append(
                f"{tx_dir}: unknown entry in recovery journal "
                f"directory; left untouched")
            kept.append(tx_dir)
            continue
        journal_path = tx_dir / "journal.json"
        if not journal_path.is_file():
            # The journal file is written before any backup or target
            # write, so its absence means the crash happened before
            # anything was touched.
            errors = _cleanup_journal(target, tx_dir, False)
            if errors:
                problems.extend(errors)
                kept.append(tx_dir)
            else:
                notes.append(
                    f"{tx_dir.name}: incomplete journal with no "
                    f"journal.json cleaned; no target writes had begun")
            continue
        try:
            data = json.loads(journal_path.read_text(encoding="utf-8"))
        except (ValueError, UnicodeDecodeError, OSError) as exc:
            problems.append(
                f"{tx_dir}: journal.json is corrupt ({exc}); left "
                f"untouched for manual inspection, tree unchanged "
                f"by recovery")
            kept.append(tx_dir)
            continue
        validation = _validate_journal(data)
        if validation:
            problems.append(
                f"{tx_dir}: invalid journal ({'; '.join(validation)}); "
                f"left untouched, tree unchanged by recovery")
            kept.append(tx_dir)
            continue
        target_created_any = target_created_any or data["target_created"]
        if data["state"] == "preparing":
            errors = _cleanup_journal(target, tx_dir, False)
            if errors:
                problems.extend(errors)
                kept.append(tx_dir)
            else:
                notes.append(
                    f"{tx_dir.name}: journal was still preparing its "
                    f"backup snapshot; no target writes had begun, "
                    f"journal cleaned, tree unchanged")
            continue
        if data["state"] == "committed":
            errors = _cleanup_journal(target, tx_dir, False)
            if errors:
                problems.extend(errors)
                kept.append(tx_dir)
            else:
                notes.append(
                    f"{tx_dir.name}: apply had committed before the "
                    f"interruption; applied tree kept, journal cleaned")
            continue
        errors, restored, removed = _rollback_entries(
            target, tx_dir, data["entries"], data["created_dirs"],
            only_paths=None)
        if errors:
            problems.extend(errors)
            kept.append(tx_dir)
            data["state"] = "rollback_failed"
            try:
                _atomic_write_json(journal_path, data)
            except OSError:
                pass
        else:
            cleanup_errors = _cleanup_journal(target, tx_dir, False)
            if cleanup_errors:
                problems.extend(cleanup_errors)
                kept.append(tx_dir)
            else:
                recovered.extend(restored + removed)
                notes.append(
                    f"{tx_dir.name}: interrupted apply rolled back "
                    f"({len(restored)} file(s) restored, "
                    f"{len(removed)} created file(s) removed, "
                    f"created directories removed)")
    if kept:
        report.journal_kept = ", ".join(str(k) for k in kept)
    else:
        try:
            root.rmdir()
        except OSError:
            pass
        if target_created_any and target.is_dir():
            try:
                target.rmdir()
                notes.append(
                    "target directory created by the interrupted apply "
                    "removed")
            except OSError:
                pass
        if target.is_dir():
            _fsync_dir(target)
    report.applied = recovered
    if problems:
        report.add("recovery", FAIL, "; ".join(problems + notes))
    else:
        report.add("recovery", PASS,
                   "; ".join(notes) or "recovery journal cleaned")
    return report



# --------------------------------------------------------------------------
# verify orchestration
# --------------------------------------------------------------------------

def verify(source: Path, staging_dir: Path | None, apply_to: Path | None,
           run_test_suite: bool, timeout: int, force_overwrite: bool,
           allow_not_run_apply: bool, write_hook=None) -> Report:
    """``write_hook`` is a test-only injection point forwarded to the
    journaled apply; it is not exposed on the CLI."""
    report = Report(source=str(source))
    own_staging = staging_dir is None
    staging = staging_dir or Path(tempfile.mkdtemp(prefix="integration-staging-"))
    try:
        if staging.exists() and any(staging.iterdir()):
            report.add("archive_safety", FAIL,
                       f"staging dir {staging} is not empty; refusing to mix deliveries")
            return report
        staging.mkdir(parents=True, exist_ok=True)
        if source.is_dir():
            ok = stage_dir(source, staging, report)
        elif source.is_file():
            ok = stage_zip(source, staging, report)
        else:
            report.add("archive_safety", FAIL, f"source not found: {source}")
            return report
        if not ok:
            report.add("tests", NOT_RUN, "not run: staging failed")
            if apply_to:
                report.add("apply", NOT_RUN, "not applied: staging failed")
            return report
        manifest = verify_manifest(staging, report)
        if manifest is None:
            report.add("tests", NOT_RUN, "not run: manifest invalid")
            if apply_to:
                report.add("apply", NOT_RUN, "not applied: manifest invalid")
            return report
        sound = verify_paths_and_hashes(staging, manifest, report)
        if not sound:
            report.add("tests", NOT_RUN,
                       "not run: path/hash verification failed; "
                       "unverified code is never executed")
            if apply_to:
                report.add("apply", NOT_RUN, "not applied: verification failed")
            return report
        run_tests(staging, manifest, report, timeout, run_test_suite)
        if apply_to:
            if report.overall == PASS or (allow_not_run_apply
                                          and report.overall == NOT_RUN):
                apply_files(staging, manifest, apply_to, report,
                            force_overwrite, write_hook=write_hook)
            else:
                report.add("apply", NOT_RUN,
                           f"not applied: gate is {report.overall}"
                           + ("" if report.overall == FAIL else
                              " (pass --allow-not-run-apply to override NOT_RUN)"))
        return report
    finally:
        if own_staging:
            shutil.rmtree(staging, ignore_errors=True)



# --------------------------------------------------------------------------
# multi-lane staged apply (slice 3)
# --------------------------------------------------------------------------

@dataclass
class MultiReport:
    """Gate result for several deliveries applied in declared order."""
    sources: list[str]
    mode: str = "verify-multi"
    discovered: list[str] = field(default_factory=list)
    lanes: list[Report] = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    applied: list[str] = field(default_factory=list)
    rolled_back: bool = False
    journal_kept: str | None = None
    drift: dict | None = None

    def add(self, name: str, status: str, detail: str = "") -> Check:
        check = Check(name, status, detail)
        self.checks.append(check)
        return check

    @property
    def overall(self) -> str:
        statuses = {c.status for c in self.checks} | {r.overall for r in self.lanes}
        if FAIL in statuses:
            return FAIL
        if NOT_RUN in statuses or not self.lanes:
            return NOT_RUN
        return PASS

    def as_dict(self) -> dict:
        return {
            "tool": "integration_gate",
            "mode": self.mode,
            "sources": self.sources,
            "discovered": self.discovered,
            "overall": self.overall,
            "checks": [c.as_dict() for c in self.checks],
            "lanes": [r.as_dict() for r in self.lanes],
            "applied": self.applied,
            "rolled_back": self.rolled_back,
            "journal_kept": self.journal_kept,
            "drift": self.drift,
        }


def detect_path_conflicts(deliveries: list[tuple[str, dict]]) -> list[str]:
    """Conflicts between deliveries, found before anything is written.

    ``deliveries`` is [(label, listed)] in declared order, where listed
    maps tree path -> manifest entry. The same path with identical
    content is not a conflict (applied once); different content, a
    case-only difference, or file-vs-directory use of one path is.
    """
    conflicts: list[str] = []
    seen: dict[str, tuple[str, str]] = {}       # path -> (label, sha256)
    folded: dict[str, str] = {}                 # casefolded path -> path
    for label, listed in deliveries:
        for rel in sorted(listed):
            sha = listed[rel]["sha256"].lower()
            if rel in seen and seen[rel][1] != sha:
                conflicts.append(
                    f"{rel}: delivered with different content by "
                    f"{seen[rel][0]} and {label}")
            elif rel not in seen:
                seen[rel] = (label, sha)
            fold = rel.casefold()
            if fold in folded and folded[fold] != rel:
                conflicts.append(
                    f"{folded[fold]} vs {rel}: paths differ only in case "
                    f"and collide on case-insensitive filesystems")
            else:
                folded.setdefault(fold, rel)
    all_paths = set(seen)
    for rel in sorted(all_paths):
        parts = PurePosixPath(rel).parts
        for i in range(1, len(parts)):
            prefix = "/".join(parts[:i])
            if prefix in all_paths:
                conflicts.append(
                    f"{prefix}: delivered as a file but {rel} needs it "
                    f"as a directory")
    # Dedupe, preserving order (one clash can be seen from both sides).
    return list(dict.fromkeys(conflicts))


def verify_multi(sources: list[Path], staging_root: Path | None = None,
                 apply_to: Path | None = None, run_test_suite: bool = True,
                 timeout: int = 600, force_overwrite: bool = False,
                 allow_not_run_apply: bool = False,
                 write_hook=None) -> MultiReport:
    """Stage, verify and test every delivery, then apply them into
    ``apply_to`` in the declared order -- or write nothing at all.

    ``write_hook(rel, index)``, when given, is called before each file
    write during the apply; tests use it to inject a mid-apply failure,
    a concurrent target change, or a process kill and prove the
    journal/rollback/recovery. It is not exposed on the CLI. The apply
    itself is the slice-4 journaled apply: durable recovery journal +
    backup snapshot before the first write, concurrent-modification
    checks before each write, backup disk-full fail-safe.
    """
    report = MultiReport(sources=[str(s) for s in sources])
    if not sources:
        report.add("deliveries", FAIL, "no deliveries declared")
        return report
    own_staging = staging_root is None
    root = staging_root or Path(tempfile.mkdtemp(prefix="integration-multi-"))
    try:
        if root.exists() and any(root.iterdir()):
            report.add("archive_safety", FAIL,
                       f"staging root {root} is not empty; "
                       f"refusing to mix deliveries")
            return report
        root.mkdir(parents=True, exist_ok=True)

        # Phase 1: gate every delivery. Nothing is written to the tree.
        gated: list[tuple[Report, Path, dict | None]] = []
        for index, source in enumerate(sources):
            lane_report = Report(source=str(source))
            staging = root / f"{index:02d}"
            staging.mkdir(parents=True)
            if source.is_dir():
                ok = stage_dir(source, staging, lane_report)
            elif source.is_file():
                ok = stage_zip(source, staging, lane_report)
            else:
                lane_report.add("archive_safety", FAIL,
                                f"source not found: {source}")
                ok = False
            manifest = None
            if ok:
                manifest = verify_manifest(staging, lane_report)
            if manifest is not None:
                if verify_paths_and_hashes(staging, manifest, lane_report):
                    run_tests(staging, manifest, lane_report, timeout,
                              run_test_suite)
                else:
                    lane_report.add(
                        "tests", NOT_RUN,
                        "not run: path/hash verification failed; "
                        "unverified code is never executed")
                    manifest = None
            elif ok:
                lane_report.add("tests", NOT_RUN, "not run: manifest invalid")
            else:
                lane_report.add("tests", NOT_RUN, "not run: staging failed")
            report.lanes.append(lane_report)
            gated.append((lane_report, staging, manifest))

        # Phase 2: cross-delivery path conflicts, still before any write.
        labels = [r.lane or r.source for r, _, _ in gated]
        if all(manifest is not None for _, _, manifest in gated):
            conflicts = detect_path_conflicts(
                [(label, manifest["_listed"])
                 for label, (_, _, manifest) in zip(labels, gated)])
            if conflicts:
                report.add("path_conflicts", FAIL,
                           "nothing written: " + "; ".join(conflicts))
            else:
                report.add("path_conflicts", PASS,
                           f"no path conflicts across "
                           f"{len(gated)} deliveries")
        else:
            conflicts = []
            report.add("path_conflicts", NOT_RUN,
                       "not checked: a delivery failed verification")
        if apply_to is None:
            return report

        # Phase 3: apply, in declared order, or not at all.
        failed = [label for label, (r, _, _) in zip(labels, gated)
                  if r.overall == FAIL]
        not_run = [label for label, (r, _, _) in zip(labels, gated)
                   if r.overall == NOT_RUN]
        if failed or conflicts:
            why = []
            if failed:
                why.append(f"gate FAIL: {', '.join(failed)}")
            if conflicts:
                why.append("path conflicts above")
            report.add("apply", NOT_RUN,
                       "not applied, nothing written: " + "; ".join(why))
            return report
        if not_run and not allow_not_run_apply:
            report.add("apply", NOT_RUN,
                       f"not applied, nothing written: gate NOT_RUN for "
                       f"{', '.join(not_run)} "
                       f"(pass --allow-not-run-apply to override)")
            return report

        union: dict[str, dict] = {}
        for _, _, manifest in gated:
            for rel, entry in manifest["_listed"].items():
                union.setdefault(rel, entry)
        dest_conflicts = _destination_conflicts(union, apply_to,
                                                force_overwrite)
        if dest_conflicts:
            report.add("apply", FAIL,
                       "preflight blocked apply, nothing written: "
                       + "; ".join(dest_conflicts))
            return report

        # Declared-order plan, identical duplicates applied once; the
        # journaled apply snapshots backups durably before writing.
        plan: list[tuple[str, Path, str]] = []
        planned: set[str] = set()
        deduped: list[str] = []
        for _, staging, manifest in gated:
            for rel in sorted(manifest["_listed"]):
                if rel in planned:
                    deduped.append(rel)   # identical content, once
                    continue
                planned.add(rel)
                plan.append((rel, staging / rel,
                             manifest["_listed"][rel]["sha256"]))
        result = _journaled_apply(plan, apply_to, write_hook)
        report.rolled_back = result["rolled_back"]
        detail = (f"{len(result['written'])} files applied from "
                  f"{len(gated)} deliveries in declared order into "
                  f"{apply_to} (durable recovery journal written "
                  f"before apply, removed after commit)")
        if deduped:
            detail += (f"; {len(deduped)} identical duplicate paths "
                       f"applied once: {', '.join(sorted(set(deduped)))}")
        _apply_result_checks(report, result, apply_to, detail)
        return report
    finally:
        if own_staging:
            shutil.rmtree(root, ignore_errors=True)



# --------------------------------------------------------------------------
# tree-manifest sync + verify-all-lanes (slice 5; slice 6 records the
# executable bit and empty directories, manifest version 2; slice 7
# records symlink entries and their targets, manifest version 3,
# strictly without following any link; slice 8 detects a file,
# symlink or directory changing during the inventory/hashing itself
# and FAILs writing nothing, same manifest version 3)
# --------------------------------------------------------------------------

TREE_MANIFEST_VERSION = 3


def _utf8_encodable(text: str) -> bool:
    """True when text can be written to the JSON manifest faithfully.

    A symlink target with non-UTF-8 bytes arrives from readlink with
    surrogate escapes; recording it would either crash the write or
    silently change the target, so it is a named problem instead.
    """
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


_SIGNATURE_FIELDS = ("identity", "kind", "mode", "size", "mtime",
                     "ctime", "link count")


def _stat_signature(st: os.stat_result) -> tuple:
    """Metadata signature for inventory-stability checks (slice 8).

    Identity (device+inode), kind, permission mode (the executable
    bit included), size, mtime/ctime in nanoseconds and link count.
    atime is deliberately excluded: reading a file, readlink-ing a
    link or listing a directory may update it, and that is this
    tool's own doing, not a concurrent change. A same-size in-place
    overwrite with its mtime restored still moves ctime, which no
    ordinary writer can set back.
    """
    return ((st.st_dev, st.st_ino), stat.S_IFMT(st.st_mode),
            stat.S_IMODE(st.st_mode), st.st_size, st.st_mtime_ns,
            st.st_ctime_ns, st.st_nlink)


def _signature_changes(before: tuple, after: tuple) -> list[str]:
    return [label for label, old, new
            in zip(_SIGNATURE_FIELDS, before, after) if old != new]


def _changed_during(rel: str, details: list[str]) -> str:
    return (f"{rel}: changed during inventory "
            f"({'; '.join(details)}); re-run after writers stop "
            f"-- nothing was written")


def _record_symlink(rel: str, path: Path, symlinks: list[dict],
                    problems: list[str],
                    snapshots: list[dict] | None = None,
                    expected: tuple | None = None) -> None:
    """Record one symlink by its verbatim target; never follow it.

    The target string is inventory data only -- relative, absolute,
    escaping the tree or dangling, it is recorded exactly as readlink
    returns it and is never opened, descended into or recreated.
    Slice 8: lstat/readlink/lstat/readlink must all agree (signature
    and target, and with the signature seen when the walk first met
    the link); a link retargeted or replaced mid-recording is a
    named problem, not a recorded entry, so no manifest is written
    from a torn inventory.
    """
    reason = unsafe_path_reason(rel)
    if reason:
        problems.append(f"{rel}: {reason}")
        return
    try:
        before = os.lstat(path)
        if not stat.S_ISLNK(before.st_mode):
            problems.append(_changed_during(rel, [
                "symlink was replaced by a non-symlink before it "
                "could be recorded (not followed)"]))
            return
        target = os.readlink(path)
        after = os.lstat(path)
        if not stat.S_ISLNK(after.st_mode):
            problems.append(_changed_during(rel, [
                "symlink was replaced by a non-symlink while its "
                "target was being read (not followed)"]))
            return
        target_again = os.readlink(path)
    except OSError as exc:
        problems.append(_changed_during(rel, [
            f"symlink vanished or became unreadable while its "
            f"target was being read without following it: {exc}"]))
        return
    details = []
    if expected is not None:
        details += [f"{label} changed before recording"
                    for label in _signature_changes(
                        expected, _stat_signature(before))]
    details += [f"symlink {label} changed while its target was "
                f"being read"
                for label in _signature_changes(
                    _stat_signature(before), _stat_signature(after))]
    if target != target_again:
        details.append(
            f"symlink target changed while it was being read "
            f"({target!r} -> {target_again!r})")
    if details:
        problems.append(_changed_during(rel, details))
        return
    if not target or "\x00" in target or not _utf8_encodable(target):
        problems.append(
            f"{rel}: symlink target cannot be recorded faithfully "
            f"in JSON (empty, NUL or non-UTF-8)")
        return
    symlinks.append({"path": rel, "target": target})
    if snapshots is not None:
        snapshots.append({"rel": rel, "path": path, "kind": "symlink",
                          "signature": _stat_signature(after),
                          "target": target})


def _hash_file_no_follow(path: Path,
                         expected: tuple | None = None
                         ) -> tuple[str, int, bool, tuple]:
    """SHA-256, size, executable bit and metadata signature of a
    regular file, opened with O_NOFOLLOW where available so a path
    swapped for a symlink after the inventory check FAILs instead of
    being read through a link that may exit the tree.

    Slice 8 stability: the signature seen when the walk first met
    the file, the lstat before opening, the descriptor's fstat
    before and after reading, the byte count actually read and a
    final lstat of the path must all agree. A file appended to,
    truncated, overwritten in place (same size and restored mtime
    included -- ctime moves), chmodded, replaced by another regular
    file or by a symlink, or vanishing mid-hash raises ValueError
    naming the change instead of recording a torn hash/size pair.
    Raises OSError/ValueError; links are never followed.
    """
    before_path = os.lstat(path)
    if not stat.S_ISREG(before_path.st_mode):
        if stat.S_ISLNK(before_path.st_mode):
            raise ValueError(
                "changed during inventory hashing: path became a "
                "symlink (not followed); re-run after writers stop")
        raise ValueError("not a regular file")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) \
        | getattr(os, "O_BINARY", 0)
    try:
        fd = os.open(path, flags)
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            raise ValueError(
                "changed during inventory hashing: path became a "
                "symlink (not followed); re-run after writers stop"
            ) from exc
        raise
    try:
        before_fd = os.fstat(fd)
        if not stat.S_ISREG(before_fd.st_mode):
            raise ValueError("not a regular file")
        details = []
        if expected is not None:
            details += [f"{label} changed before hashing began"
                        for label in _signature_changes(
                            expected, _stat_signature(before_path))]
        details += [f"{label} changed between lstat and open"
                    for label in _signature_changes(
                        _stat_signature(before_path),
                        _stat_signature(before_fd))]
        if details:
            raise ValueError(
                "changed during inventory hashing ("
                + "; ".join(details)
                + "); re-run after writers stop")
        digest = hashlib.sha256()
        bytes_read = 0
        while True:
            chunk = os.read(fd, 1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
            bytes_read += len(chunk)
        after_fd = os.fstat(fd)
        details = [f"{label} changed while the file was being hashed"
                   for label in _signature_changes(
                       _stat_signature(before_fd),
                       _stat_signature(after_fd))]
        if bytes_read != before_fd.st_size:
            details.append(
                f"bytes read ({bytes_read}) != size before hashing "
                f"({before_fd.st_size})")
        if bytes_read != after_fd.st_size:
            details.append(
                f"bytes read ({bytes_read}) != size after hashing "
                f"({after_fd.st_size})")
        try:
            after_path = os.lstat(path)
        except OSError as exc:
            details.append(
                f"path vanished or became unreadable before "
                f"hashing finished: {exc}")
        else:
            if stat.S_ISLNK(after_path.st_mode):
                details.append(
                    "path was replaced by a symlink while the file "
                    "was being hashed (not followed)")
            details += [
                f"path {label} no longer matches the hashed file"
                for label in _signature_changes(
                    _stat_signature(after_fd),
                    _stat_signature(after_path))]
        if details:
            # The same field can be named by the descriptor and by
            # the path check; name each distinct detail once.
            raise ValueError(
                "changed during inventory hashing ("
                + "; ".join(dict.fromkeys(details))
                + "); re-run after writers stop")
        return (digest.hexdigest(), after_fd.st_size,
                bool(after_fd.st_mode & 0o111),
                _stat_signature(after_fd))
    finally:
        os.close(fd)


def _inventory_listing(names) -> frozenset:
    """Directory listing as inventory sees it: ignored names
    (__pycache__, the journal, .git, bytecode, ...) excluded, so
    churn inside ignored content does not fail an inventory whose
    recorded entries are all still exact."""
    return frozenset(
        name for name in names
        if name not in IGNORED_PARTS
        and PurePosixPath(name).suffix not in IGNORED_SUFFIXES)


def _verify_inventory_snapshots(snapshots: list[dict],
                                problems: list[str]) -> None:
    """Re-verify everything recorded, once the walk has finished.

    Slice 8: a file or symlink that changed after it was recorded
    but before the inventory ended (size/mtime/ctime/identity/mode,
    or a link's target), an empty directory that stopped being
    empty, and a visited directory that was replaced or gained/lost
    a non-ignored entry are all named problems, so the manifest is
    not written (sync) and --check FAILs as changed-during-
    inventory rather than as ordinary drift. Directories are
    compared by identity/kind and non-ignored listing only, not by
    timestamps: ignored churn (__pycache__ appearing, say) moves a
    directory's mtime without making any recorded entry a lie.
    Nothing is followed: lstat/readlink/listdir only (the tree root
    itself, an explicit operator path, is stat-ed).
    """
    for snap in snapshots:
        rel, path, kind = snap["rel"], snap["path"], snap["kind"]
        label = "tree root" if rel == "." else rel
        try:
            st = os.stat(path) if snap.get("stat_follow") \
                else os.lstat(path)
        except OSError as exc:
            problems.append(_changed_during(label, [
                f"{kind.replace('_', ' ')} vanished or became "
                f"unreadable after it was recorded: {exc}"]))
            continue
        details = []
        expected_kind = {"file": stat.S_ISREG, "symlink": stat.S_ISLNK,
                         "empty_directory": stat.S_ISDIR,
                         "directory": stat.S_ISDIR}[kind]
        if not expected_kind(st.st_mode):
            became = ("a symlink (not followed)"
                      if stat.S_ISLNK(st.st_mode) else "a different kind")
            details.append(
                f"{kind.replace('_', ' ')} was replaced by {became} "
                f"after it was recorded")
        changes = _signature_changes(snap["signature"],
                                     _stat_signature(st))
        if kind in ("file", "symlink"):
            details += [f"{field} changed after it was recorded"
                        for field in changes]
        else:
            details += [f"{field} changed after it was visited"
                        for field in changes
                        if field in ("identity", "kind")]
        if kind == "symlink" and stat.S_ISLNK(st.st_mode):
            try:
                target = os.readlink(path)
            except OSError as exc:
                details.append(
                    f"symlink target became unreadable after it was "
                    f"recorded: {exc}")
            else:
                if target != snap["target"]:
                    details.append(
                        f"symlink target changed after it was "
                        f"recorded ({snap['target']!r} -> {target!r})")
        if kind in ("empty_directory", "directory") \
                and stat.S_ISDIR(st.st_mode):
            try:
                names = os.listdir(path)
            except OSError as exc:
                details.append(
                    f"directory became unreadable after it was "
                    f"visited: {exc}")
            else:
                if kind == "empty_directory" and names:
                    details.append(
                        "empty directory is no longer empty "
                        f"({', '.join(sorted(names)[:5])} appeared)")
                elif kind == "directory":
                    now = _inventory_listing(names)
                    added = sorted(now - snap["listing"])
                    removed = sorted(snap["listing"] - now)
                    if added:
                        details.append(
                            "entries appeared in a directory already "
                            f"inventoried ({', '.join(added[:5])})")
                    if removed:
                        details.append(
                            "entries disappeared from a directory "
                            f"already inventoried "
                            f"({', '.join(removed[:5])})")
        if details:
            problems.append(_changed_during(
                label, list(dict.fromkeys(details))))


def _tree_entries(tree: Path,
                  manifest_path: Path
                  ) -> tuple[list[dict], list[str], list[dict],
                             list[str]]:
    """Inventory every regular file, empty directory and symlink
    under tree, deterministically, without following any link.

    Returns (file entries, empty directories, symlink entries,
    problems). Each file entry carries path/SHA-256/bytes plus its
    executable bit (any of 0o111; slice 6). A directory is recorded
    as empty only when it is physically empty -- a directory holding
    only an empty subdirectory is represented by that subdirectory,
    one holding only a symlink is not empty, and one holding only
    ignored content (__pycache__, the journal, ...) is not empty and
    not recorded, exactly as its content is not inventoried. The
    tree root itself is never recorded. Each symlink (slice 7) is
    recorded by path and verbatim target via readlink only: link
    targets are never opened, hashed or descended into, so a link
    pointing outside the tree contributes its target string and
    nothing else. Slice 8: the inventory must also be stable while
    it is taken -- each file's signature is compared from first
    sight through hashing, each symlink's through readlink, and
    every recorded file/symlink/empty directory plus every visited
    directory's identity and non-ignored listing is re-verified
    after the walk; anything that changed during the inventory is
    a named problem and no manifest is written from it.

    Excludes the tree manifest itself, the recovery journal, .git,
    __pycache__ and bytecode (ignored names are excluded whatever
    their type, symlink included). Windows-unsafe names and
    case-only collisions between any recorded paths -- file, empty
    directory or symlink, including a recorded path beneath a
    case-variant of another -- are problems, not entries:
    inventorying them would bless a tree that extracts differently
    on another host.
    """
    entries: list[dict] = []
    empty_dirs: list[str] = []
    symlinks: list[dict] = []
    problems: list[str] = []
    snapshots: list[dict] = []
    folded: dict[str, str] = {}
    manifest_absolute = Path(os.path.abspath(manifest_path))
    for dirpath, dirnames, filenames in os.walk(tree,
                                                followlinks=False):
        here = Path(dirpath)
        rel_here = "." if here == tree \
            else here.relative_to(tree).as_posix()
        label_here = "tree root" if rel_here == "." else rel_here
        listing = _inventory_listing([*dirnames, *filenames])
        try:
            # The root is the operator's explicit path and may itself
            # be a symlink; every directory below it is lstat-ed, so
            # a sub-directory swapped for a link is never followed.
            dir_stat = os.stat(here) if here == tree \
                else os.lstat(here)
        except OSError as exc:
            problems.append(_changed_during(label_here, [
                f"directory vanished or became unreadable during "
                f"the walk: {exc}"]))
            dir_stat = None
        if dir_stat is not None \
                and not stat.S_ISDIR(dir_stat.st_mode):
            became = ("a symlink (not followed)"
                      if stat.S_ISLNK(dir_stat.st_mode)
                      else "a non-directory")
            problems.append(_changed_during(label_here, [
                f"directory was replaced by {became} during "
                f"the walk"]))
            dir_stat = None
        if here != tree and not dirnames and not filenames:
            rel = rel_here
            reason = unsafe_path_reason(rel)
            if reason:
                problems.append(f"{rel}: {reason}")
            else:
                empty_dirs.append(rel)
                if dir_stat is not None:
                    snapshots.append({
                        "rel": rel, "path": here,
                        "kind": "empty_directory",
                        "signature": _stat_signature(dir_stat)})
        elif dir_stat is not None:
            snapshots.append({
                "rel": rel_here, "path": here, "kind": "directory",
                "signature": _stat_signature(dir_stat),
                "listing": listing,
                "stat_follow": here == tree})
        kept_dirs = []
        for name in sorted(dirnames):
            child = here / name
            rel = child.relative_to(tree).as_posix()
            if name in IGNORED_PARTS:
                continue
            try:
                child_stat = os.lstat(child)
            except OSError as exc:
                problems.append(_changed_during(rel, [
                    f"directory entry vanished or became unreadable "
                    f"during the walk: {exc}"]))
                continue
            if stat.S_ISLNK(child_stat.st_mode):
                # Recorded, never descended into.
                _record_symlink(rel, child, symlinks, problems,
                                snapshots,
                                _stat_signature(child_stat))
                continue
            if not stat.S_ISDIR(child_stat.st_mode):
                problems.append(_changed_during(rel, [
                    "directory was replaced by a non-directory "
                    "during the walk"]))
                continue
            kept_dirs.append(name)
        dirnames[:] = kept_dirs
        for name in sorted(filenames):
            path = here / name
            rel = path.relative_to(tree).as_posix()
            if is_ignored(PurePosixPath(rel)):
                continue
            try:
                first_stat = os.lstat(path)
            except OSError as exc:
                problems.append(_changed_during(rel, [
                    f"file vanished or became unreadable during "
                    f"the walk: {exc}"]))
                continue
            first_signature = _stat_signature(first_stat)
            if stat.S_ISLNK(first_stat.st_mode):
                # Checked before the manifest exclusion: a symlink
                # pointing at the manifest is an entry of its own,
                # and the manifest path itself being a symlink is
                # refused by sync_tree_manifest before inventory.
                _record_symlink(rel, path, symlinks, problems,
                                snapshots, first_signature)
                continue
            if Path(os.path.abspath(path)) == manifest_absolute:
                # The manifest is excluded from its own inventory,
                # but it must not change under the inventory either:
                # sync/check act on the version that was there when
                # the walk began, or fail naming the change.
                snapshots.append({"rel": rel, "path": path,
                                  "kind": "file",
                                  "signature": first_signature})
                continue
            try:
                if os.path.samefile(path, manifest_path):
                    snapshots.append({"rel": rel, "path": path,
                                      "kind": "file",
                                      "signature": first_signature})
                    continue
            except OSError:
                pass
            if not stat.S_ISREG(first_stat.st_mode):
                problems.append(f"{rel}: not a regular file")
                continue
            reason = unsafe_path_reason(rel)
            if reason:
                problems.append(f"{rel}: {reason}")
                continue
            fold = rel.casefold()
            if fold in folded and folded[fold] != rel:
                problems.append(
                    f"{folded[fold]} vs {rel}: paths differ only in case "
                    f"and collide on case-insensitive filesystems")
                continue
            folded.setdefault(fold, rel)
            try:
                sha, size, executable, signature = \
                    _hash_file_no_follow(path, first_signature)
            except (OSError, ValueError) as exc:
                if str(exc).startswith("changed during inventory"):
                    problems.append(
                        f"{rel}: {exc} -- nothing was written")
                else:
                    problems.append(
                        f"{rel}: cannot inventory without following "
                        f"links: {exc}")
                continue
            entries.append({"path": rel,
                            "sha256": sha,
                            "bytes": size,
                            "executable": executable})
            snapshots.append({"rel": rel, "path": path,
                              "kind": "file",
                              "signature": signature})
    entries.sort(key=lambda e: e["path"])
    empty_dirs.sort()
    symlinks.sort(key=lambda e: e["path"])
    # Slice 8: nothing recorded may have changed while the rest of
    # the tree was being inventoried, and no visited directory may
    # have been replaced or gained/lost a non-ignored entry.
    _verify_inventory_snapshots(snapshots, problems)
    # No recorded path may collide, case-insensitively, with another
    # recorded path or with anything beneath a case-variant of one:
    # on a case-insensitive filesystem "Foo" (empty, or a symlink)
    # and "foo/x.py" name the same directory, so the recorded tree
    # would be a lie there. Files were already checked against each
    # other above; this covers empty directories and symlinks
    # against every recorded kind.
    recorded = ([e["path"] for e in entries] + empty_dirs
                + [e["path"] for e in symlinks])
    recorded_folds: dict[str, str] = {}
    ancestor_folds: dict[str, str] = {}
    for rel in recorded:
        fold = rel.casefold()
        recorded_folds.setdefault(fold, rel)
        parts = fold.split("/")
        for i in range(1, len(parts)):
            ancestor_folds.setdefault("/".join(parts[:i]), rel)
    for rel in empty_dirs + [e["path"] for e in symlinks]:
        fold = rel.casefold()
        clash = None
        if recorded_folds.get(fold) not in (None, rel):
            clash = recorded_folds[fold]
        elif fold in ancestor_folds:
            clash = ancestor_folds[fold]
        else:
            parts = fold.split("/")
            for i in range(1, len(parts)):
                ancestor = "/".join(parts[:i])
                if ancestor in recorded_folds:
                    clash = recorded_folds[ancestor]
                    break
        if clash is not None:
            problems.append(
                f"{rel} vs {clash}: recorded paths collide on "
                f"case-insensitive filesystems or one contains "
                f"the other")
    # The same collision can be seen from both sides; name it once.
    problems = list(dict.fromkeys(problems))
    return entries, empty_dirs, symlinks, problems


def _tree_manifest_document(entries: list[dict],
                            empty_dirs: list[str],
                            symlinks: list[dict]) -> dict:
    return {
        "tool": "integration_gate",
        "kind": "tree-manifest",
        "version": TREE_MANIFEST_VERSION,
        "file_count": len(entries),
        "total_bytes": sum(e["bytes"] for e in entries),
        "files": entries,
        "empty_directory_count": len(empty_dirs),
        "empty_directories": empty_dirs,
        "symlink_count": len(symlinks),
        "symlinks": symlinks,
    }


def build_tree_manifest(tree: Path,
                        manifest_path: Path | None = None) -> dict:
    """Deterministic whole-tree inventory (no timestamp, sorted)."""
    manifest_path = manifest_path or tree / TREE_MANIFEST_NAME
    entries, empty_dirs, symlinks, problems = _tree_entries(
        tree, manifest_path)
    if problems:
        raise ValueError("; ".join(problems))
    return _tree_manifest_document(entries, empty_dirs, symlinks)


def _load_tree_manifest(path: Path) -> tuple[dict | None, list[str]]:
    """Load and validate an existing tree manifest; never guess."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return None, [f"{path.name} is not valid JSON: {exc}"]
    problems: list[str] = []
    if not isinstance(data, dict) or data.get("kind") != "tree-manifest":
        problems.append(f"{path.name}: kind is not 'tree-manifest'")
    if isinstance(data, dict):
        # Versions 1 (slice 5) and 2 (slice 6) stay readable --
        # missing executable bits read as false and missing
        # empty-directory / symlink lists as empty, so drift names
        # exactly what the older manifest could not record. Anything
        # else is never guessed at.
        version = data.get("version", 1)
        if isinstance(version, bool) or version not in (
                1, 2, TREE_MANIFEST_VERSION):
            problems.append(
                f"{path.name}: unsupported tree-manifest version "
                f"{version!r}")
    files = data.get("files") if isinstance(data, dict) else None
    if not isinstance(files, list):
        problems.append(f"{path.name}: files is not a list")
        return None, problems
    seen: set[str] = set()
    for entry in files:
        if not isinstance(entry, dict):
            problems.append(f"{path.name}: file entry is not an object")
            continue
        rel, sha, size = (entry.get("path"), entry.get("sha256"),
                          entry.get("bytes"))
        if not isinstance(rel, str) or unsafe_path_reason(rel):
            problems.append(f"{path.name}: unsafe entry path {rel!r}")
            continue
        if rel in seen:
            problems.append(f"{path.name}: duplicate entry {rel!r}")
        seen.add(rel)
        if (not isinstance(sha, str) or len(sha) != 64
                or any(c not in "0123456789abcdef" for c in sha.lower())):
            problems.append(f"{path.name}: entry {rel} has no valid sha256")
        if not isinstance(size, int) or isinstance(size, bool) or size < 0:
            problems.append(f"{path.name}: entry {rel} has no valid bytes")
        if "executable" in entry and not isinstance(
                entry["executable"], bool):
            problems.append(
                f"{path.name}: entry {rel} has no valid executable flag")
    empty_dirs = data.get("empty_directories", [])
    recorded_empty: list[str] = []
    if not isinstance(empty_dirs, list):
        problems.append(f"{path.name}: empty_directories is not a list")
    else:
        seen_empty: set[str] = set()
        for rel in empty_dirs:
            if not isinstance(rel, str) or unsafe_path_reason(rel):
                problems.append(
                    f"{path.name}: unsafe empty-directory path {rel!r}")
                continue
            if rel in seen_empty:
                problems.append(
                    f"{path.name}: duplicate empty directory {rel!r}")
            seen_empty.add(rel)
            recorded_empty.append(rel)
    symlinks = data.get("symlinks", [])
    recorded_symlinks: list[str] = []
    if not isinstance(symlinks, list):
        problems.append(f"{path.name}: symlinks is not a list")
    else:
        seen_symlinks: set[str] = set()
        for entry in symlinks:
            if not isinstance(entry, dict):
                problems.append(
                    f"{path.name}: symlink entry is not an object")
                continue
            rel, target = entry.get("path"), entry.get("target")
            if not isinstance(rel, str) or unsafe_path_reason(rel):
                problems.append(
                    f"{path.name}: unsafe symlink path {rel!r}")
                continue
            if rel in seen_symlinks:
                problems.append(
                    f"{path.name}: duplicate symlink {rel!r}")
            seen_symlinks.add(rel)
            recorded_symlinks.append(rel)
            # The target is recorded verbatim and never followed, so
            # absolute, escaping and dangling targets are all valid
            # inventory; only a target that cannot be represented
            # faithfully is corrupt.
            if (not isinstance(target, str) or not target
                    or "\x00" in target
                    or not _utf8_encodable(target)):
                problems.append(
                    f"{path.name}: symlink {rel} has no valid target")
    # Across every recorded kind, one path names one thing: the same
    # path recorded twice (as file and symlink, say), two paths
    # differing only in case, or a recorded path beneath another
    # recorded path (an empty directory or symlink containing
    # recorded entries) can never describe a real tree.
    recorded = sorted(seen) + recorded_empty + recorded_symlinks
    counts: dict[str, int] = {}
    for rel in recorded:
        counts[rel] = counts.get(rel, 0) + 1
    for rel in sorted(counts):
        if counts[rel] > 1:
            problems.append(
                f"{path.name}: path {rel!r} is recorded more than once")
    fold_map: dict[str, str] = {}
    for rel in recorded:
        fold = rel.casefold()
        if fold in fold_map and fold_map[fold] != rel:
            problems.append(
                f"{path.name}: recorded paths {fold_map[fold]!r} and "
                f"{rel!r} differ only in case")
        fold_map.setdefault(fold, rel)
    for rel in recorded:
        parts = rel.casefold().split("/")
        for i in range(1, len(parts)):
            ancestor = fold_map.get("/".join(parts[:i]))
            if ancestor is not None:
                problems.append(
                    f"{path.name}: recorded path {rel!r} is beneath "
                    f"recorded path {ancestor!r}")
                break
    return (None, problems) if problems else (data, [])


def _manifest_drift(old_files: list[dict], new_files: list[dict],
                    old_empty_dirs=(), new_empty_dirs=(),
                    old_symlinks=(), new_symlinks=()) -> dict:
    """Named drift between a recorded manifest and the live tree.

    Content changes stay in "changed"; an executable-bit flip with
    identical content is its own kind so --check says what actually
    moved. A version 1 entry has no executable flag and reads as
    not-executable. Empty-directory additions/removals are named
    separately from file additions/removals, and so are symlink
    additions/removals and target changes (slice 7; a version 1/2
    manifest has no symlink list and reads as empty). A path that
    changed kind -- file replaced by a symlink, say -- is named in
    both kinds it left and entered.
    """
    old = {e["path"]: e for e in old_files}
    new = {e["path"]: e for e in new_files}
    common = set(old) & set(new)
    old_links = {e["path"]: e["target"] for e in old_symlinks}
    new_links = {e["path"]: e["target"] for e in new_symlinks}
    return {
        "added": sorted(set(new) - set(old)),
        "removed": sorted(set(old) - set(new)),
        "changed": sorted(
            rel for rel in common
            if old[rel]["sha256"].lower() != new[rel]["sha256"].lower()
            or old[rel]["bytes"] != new[rel]["bytes"]),
        "executable_changed": sorted(
            rel for rel in common
            if bool(old[rel].get("executable", False))
            != bool(new[rel].get("executable", False))),
        "empty_directories_added": sorted(
            set(new_empty_dirs) - set(old_empty_dirs)),
        "empty_directories_removed": sorted(
            set(old_empty_dirs) - set(new_empty_dirs)),
        "symlinks_added": sorted(set(new_links) - set(old_links)),
        "symlinks_removed": sorted(set(old_links) - set(new_links)),
        "symlink_target_changed": sorted(
            rel for rel in set(old_links) & set(new_links)
            if old_links[rel] != new_links[rel]),
    }


_DRIFT_LABELS = {
    "added": "added",
    "removed": "removed",
    "changed": "changed",
    "executable_changed": "executable-bit changed",
    "empty_directories_added": "empty directories added",
    "empty_directories_removed": "empty directories removed",
    "symlinks_added": "symlinks added",
    "symlinks_removed": "symlinks removed",
    "symlink_target_changed": "symlink target changed",
}


def _drift_detail(drift: dict, cap: int = 20) -> str:
    parts = []
    for kind, label in _DRIFT_LABELS.items():
        paths = drift.get(kind, [])
        if paths:
            shown = ", ".join(paths[:cap])
            if len(paths) > cap:
                shown += f", … (+{len(paths) - cap} more)"
            parts.append(f"{label} {len(paths)}: {shown}")
    return "; ".join(parts)


def _manifest_path_problem(tree: Path,
                           manifest_path: Path) -> str | None:
    """Why the manifest path must not be read or written, or None.

    No-follow safety (slice 7): the manifest is never read or
    written through a symlink. A manifest path that is itself a
    symlink FAILs wherever it points, and so does a path inside the
    tree that passes through a symlinked directory component -- that
    link may exit the tree, and writing the inventory through it
    would write outside the tree being inventoried. A custom
    manifest path outside the tree stays the operator's explicit
    choice (slice 5), final-component symlink excepted. An existing
    non-regular manifest (directory, fifo, ...) likewise FAILs
    untouched instead of being replaced or read.
    """
    if manifest_path.is_symlink():
        return (f"{manifest_path} is a symlink; refusing to read or "
                f"write through it -- remove it explicitly to "
                f"re-sync")
    if os.path.lexists(manifest_path) and not manifest_path.is_file():
        return (f"{manifest_path} exists and is not a regular file; "
                f"left untouched")
    tree_absolute = Path(os.path.abspath(tree))
    manifest_absolute = Path(os.path.abspath(manifest_path))
    try:
        rel = manifest_absolute.relative_to(tree_absolute)
    except ValueError:
        return None
    current = tree_absolute
    for part in rel.parts[:-1]:
        current = current / part
        if current.is_symlink():
            return (f"manifest path passes through symlink "
                    f"{current.relative_to(tree_absolute).as_posix()} "
                    f"inside the tree; refusing to read or write "
                    f"through a link that may exit the tree")
        if os.path.lexists(current) and not current.is_dir():
            return (f"manifest path passes through "
                    f"{current.relative_to(tree_absolute).as_posix()}, "
                    f"which is not a directory; left untouched")
    return None


def sync_tree_manifest(tree: Path, manifest_path: Path | None = None,
                       check_only: bool = False) -> Report:
    """Sync tree-manifest.json to the tree, or verify it (--check).

    Check mode never writes: missing manifest is NOT_RUN, drift FAILs
    naming added/removed/changed paths, executable-bit changes,
    empty-directory additions/removals (slice 6) and symlink
    additions/removals and target changes (slice 7). A file,
    symlink or directory changing during the inventory itself
    (slice 8) FAILs both modes naming it changed during inventory
    and writes nothing. Sync mode
    writes atomically and only when content changes, upgrading a
    version 1/2 manifest to version 3; a corrupt existing manifest
    FAILs in both modes and is left untouched, and so does a
    manifest path that is a symlink or passes through one inside
    the tree -- the inventory is never read or written through a
    link. A pending recovery journal blocks both modes until
    recover has run.
    """
    # Lexically absolute, so a ".." component cannot smuggle the
    # write through a symlinked directory the guard would not see.
    manifest_path = Path(os.path.abspath(
        manifest_path or tree / TREE_MANIFEST_NAME))
    report = Report(source=str(tree), lane="tree")
    if not tree.is_dir():
        report.add("tree_manifest", FAIL, f"tree not found: {tree}")
        return report
    problem = _manifest_path_problem(tree, manifest_path)
    if problem:
        report.add("tree_manifest", FAIL, problem)
        return report
    pending = _pending_journal_entries(tree)
    if pending:
        report.add("tree_manifest", FAIL,
                   f"pending recovery journal in {tree} "
                   f"({len(pending)} transaction(s)); run recover "
                   f"before syncing or checking the tree manifest -- "
                   f"a half-applied tree is not inventoried")
        report.journal_kept = str(_journal_root(tree))
        return report
    entries, empty_dirs, symlinks, problems = _tree_entries(
        tree, manifest_path)
    if problems:
        report.add("tree_manifest", FAIL,
                   "tree cannot be inventoried: " + "; ".join(problems))
        return report
    current = _tree_manifest_document(entries, empty_dirs, symlinks)
    summary = (f"{len(entries)} files, {len(empty_dirs)} empty "
               f"directories, {len(symlinks)} symlinks, "
               f"{current['total_bytes']} bytes")
    if not manifest_path.is_file():
        report.drift = _manifest_drift([], entries, [], empty_dirs,
                                       [], symlinks)
        if check_only:
            report.add("tree_manifest", NOT_RUN,
                       f"{manifest_path.name} missing in {tree}; "
                       f"run sync-tree-manifest to create it "
                       f"({summary} would be inventoried)")
        else:
            _atomic_write_json(manifest_path, current)
            report.applied = [manifest_path.name]
            report.add("tree_manifest", PASS,
                       f"created {manifest_path.name}: {summary}")
        return report
    existing, problems = _load_tree_manifest(manifest_path)
    if existing is None:
        report.add("tree_manifest", FAIL,
                   "existing tree manifest is corrupt and was left "
                   "untouched (remove it explicitly to re-sync): "
                   + "; ".join(problems))
        return report
    drift = _manifest_drift(existing["files"], entries,
                             existing.get("empty_directories", []),
                             empty_dirs,
                             existing.get("symlinks", []), symlinks)
    report.drift = drift
    has_drift = any(drift.values())
    if check_only:
        if has_drift:
            report.add("tree_manifest", FAIL,
                       f"tree drifted from {manifest_path.name}: "
                       + _drift_detail(drift))
        else:
            report.add("tree_manifest", PASS,
                       f"{manifest_path.name} matches the tree: "
                       f"{summary}")
        return report
    canonical = (json.dumps(current, ensure_ascii=False, indent=2)
                 + "\n").encode("utf-8")
    if not has_drift and manifest_path.read_bytes() == canonical:
        report.add("tree_manifest", PASS,
                   f"{manifest_path.name} already in sync: "
                   f"{summary} (not rewritten)")
        return report
    _atomic_write_json(manifest_path, current)
    report.applied = [manifest_path.name]
    detail = f"synced {manifest_path.name}: {summary}"
    if has_drift:
        detail += f"; drift absorbed: {_drift_detail(drift)}"
    elif existing.get("version", 1) != TREE_MANIFEST_VERSION:
        detail += (f"; upgraded tree manifest v"
                   f"{existing.get('version', 1)} -> "
                   f"v{TREE_MANIFEST_VERSION}")
    else:
        detail += "; formatting normalized"
    report.add("tree_manifest", PASS, detail)
    return report


def discover_lane_deliveries(root: Path) -> list[Path]:
    """Lane deliveries directly under root, in deterministic name order.

    A delivery is a ``*.zip`` file or a directory carrying
    ``manifest.json``. Other files/directories are ignored; hidden
    entries and the recovery journal are never deliveries. If root
    itself carries manifest.json it is the single delivery. Discovery
    is one level deep by design: nested deliveries must be declared
    explicitly with verify-multi so apply order stays a decision, not
    a filesystem accident.
    """
    if not root.is_dir():
        return []
    if (root / MANIFEST_NAME).is_file():
        return [root]
    found: list[Path] = []
    for child in sorted(root.iterdir(),
                        key=lambda c: (c.name.casefold(), c.name)):
        if child.name.startswith(".") or child.is_symlink():
            continue
        if child.is_file() and child.suffix.lower() == ".zip":
            found.append(child)
        elif child.is_dir() and (child / MANIFEST_NAME).is_file():
            found.append(child)
    return found


def _declared_lane(source: Path) -> str | None:
    """Lane id a delivery declares, read without staging it; None when
    unreadable (the gate itself will FAIL that delivery properly)."""
    try:
        if source.is_dir():
            data = json.loads(
                (source / MANIFEST_NAME).read_text(encoding="utf-8"))
        elif source.is_file():
            with zipfile.ZipFile(source) as zf:
                info = zf.getinfo(MANIFEST_NAME)
                if info.file_size > 1024 * 1024:
                    return None
                data = json.loads(zf.read(info).decode("utf-8"))
        else:
            return None
    except (OSError, ValueError, KeyError, zipfile.BadZipFile):
        return None
    lane = data.get("lane") if isinstance(data, dict) else None
    return lane if isinstance(lane, str) and lane else None


def verify_all_lanes(root: Path, staging_root: Path | None = None,
                     apply_to: Path | None = None,
                     run_test_suite: bool = True, timeout: int = 600,
                     force_overwrite: bool = False,
                     allow_not_run_apply: bool = False,
                     sync_tree: bool = False,
                     tree_manifest_path: Path | None = None,
                     write_hook=None) -> MultiReport:
    """Gate every delivery discovered under root as one batch.

    Exactly verify-multi over the discovered set (declared order =
    sorted discovery order), plus: no deliveries FAILs, duplicate
    declared lane ids FAIL before any apply, and --sync-tree-manifest
    (sync_tree) inventories the target tree after a successful apply.
    """
    sources = discover_lane_deliveries(root)
    if not sources:
        report = MultiReport(sources=[], mode="verify-all-lanes")
        report.add("deliveries", FAIL,
                   f"no lane deliveries found under {root} (looked for "
                   f"*.zip files and directories carrying "
                   f"{MANIFEST_NAME}, one level deep); nothing gated, "
                   f"nothing written")
        return report
    declared: dict[str, list[str]] = {}
    for source in sources:
        lane = _declared_lane(source)
        if lane:
            declared.setdefault(lane, []).append(source.name)
    duplicates = {lane: names for lane, names in declared.items()
                  if len(names) > 1}
    # Duplicate lane ids block the apply, but every delivery is still
    # gated so the report carries the full evidence.
    report = verify_multi(
        sources, staging_root=staging_root,
        apply_to=None if duplicates else apply_to,
        run_test_suite=run_test_suite, timeout=timeout,
        force_overwrite=force_overwrite,
        allow_not_run_apply=allow_not_run_apply,
        write_hook=write_hook)
    report.mode = "verify-all-lanes"
    report.discovered = [str(s) for s in sources]
    report.checks.insert(0, Check(
        "discovery", PASS,
        f"{len(sources)} deliver"
        f"{'y' if len(sources) == 1 else 'ies'} discovered under "
        f"{root} in name order: "
        + ", ".join(s.name for s in sources)))
    if duplicates:
        detail = "; ".join(
            f"lane {lane} declared by {', '.join(names)}"
            for lane, names in sorted(duplicates.items()))
        report.add("lane_uniqueness", FAIL,
                   "duplicate lane deliveries are ambiguous and block "
                   "the batch: " + detail)
        if apply_to is not None:
            report.add("apply", NOT_RUN,
                       "not applied, nothing written: duplicate lane "
                       "ids above")
        return report
    report.add("lane_uniqueness", PASS,
               f"declared lane ids are unique across "
               f"{len(sources)} deliveries")
    if sync_tree:
        applied_ok = apply_to is not None and any(
            c.name == "apply" and c.status == PASS
            for c in report.checks)
        if apply_to is None:
            report.add("tree_manifest", FAIL,
                       "--sync-tree-manifest needs --apply-to: there "
                       "is no merged tree to inventory")
        elif not applied_ok:
            report.add("tree_manifest", NOT_RUN,
                       "not synced: the batch was not applied")
        else:
            sync = sync_tree_manifest(apply_to, tree_manifest_path)
            for check in sync.checks:
                detail = check.detail
                if check.status == FAIL:
                    detail = ("files were applied but the tree "
                              "manifest was NOT synced: " + detail)
                report.add("tree_manifest", check.status, detail)
            report.drift = sync.drift
    return report


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="integration_gate", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("manifest", help="generate manifest.json for a lane dir")
    p.add_argument("root", type=Path)
    p.add_argument("--lane", required=True)
    p.add_argument("--owner", required=True)
    p.add_argument("--reviewer", default="")
    p.add_argument("--allow", action="append", required=True,
                   help="allowed path prefix, repeatable")
    p.add_argument("--test-command", nargs=argparse.REMAINDER,
                   help="argv after --, e.g. --test-command python3 -m unittest")

    p = sub.add_parser("pack", help="build deterministic ZIP from a lane dir")
    p.add_argument("root", type=Path)
    p.add_argument("zip_path", type=Path)

    p = sub.add_parser("verify", help="stage, verify, test, optionally apply")
    p.add_argument("source", type=Path, help="lane ZIP or directory")
    p.add_argument("--staging-dir", type=Path)
    p.add_argument("--apply-to", type=Path)
    p.add_argument("--no-tests", action="store_true")
    p.add_argument("--timeout", type=int, default=600)
    p.add_argument("--force-overwrite", action="store_true")
    p.add_argument("--allow-not-run-apply", action="store_true")
    p.add_argument("--report", type=Path, help="also write JSON report here")

    p = sub.add_parser(
        "verify-multi",
        help="gate several deliveries, then apply them in declared order "
             "with path-conflict detection and full rollback on failure")
    p.add_argument("sources", type=Path, nargs="+",
                   help="lane ZIPs/directories, in apply order")
    p.add_argument("--staging-dir", type=Path)
    p.add_argument("--apply-to", type=Path)
    p.add_argument("--no-tests", action="store_true")
    p.add_argument("--timeout", type=int, default=600)
    p.add_argument("--force-overwrite", action="store_true")
    p.add_argument("--allow-not-run-apply", action="store_true")
    p.add_argument("--report", type=Path, help="also write JSON report here")

    p = sub.add_parser(
        "verify-all-lanes",
        help="discover every lane delivery in a directory (ZIPs and "
             "dirs carrying manifest.json) and gate them as one batch")
    p.add_argument("root", type=Path,
                   help="directory holding the lane deliveries")
    p.add_argument("--staging-dir", type=Path)
    p.add_argument("--apply-to", type=Path)
    p.add_argument("--no-tests", action="store_true")
    p.add_argument("--timeout", type=int, default=600)
    p.add_argument("--force-overwrite", action="store_true")
    p.add_argument("--allow-not-run-apply", action="store_true")
    p.add_argument("--sync-tree-manifest", action="store_true",
                   help="after a successful apply, sync the target "
                        "tree's tree-manifest.json")
    p.add_argument("--tree-manifest", type=Path,
                   help="tree manifest path (default "
                        "<apply-to>/tree-manifest.json)")
    p.add_argument("--report", type=Path, help="also write JSON report here")

    p = sub.add_parser(
        "sync-tree-manifest",
        help="write or --check the deterministic tree-manifest.json "
             "inventory of a merged tree")
    p.add_argument("tree", type=Path)
    p.add_argument("--manifest", type=Path,
                   help="manifest path (default <tree>/tree-manifest.json)")
    p.add_argument("--check", action="store_true",
                   help="verify only, never write; drift FAILs, a "
                        "missing manifest is NOT_RUN")
    p.add_argument("--report", type=Path, help="also write JSON report here")

    p = sub.add_parser(
        "recover",
        help="roll back an interrupted apply from its durable recovery "
             "journal in TARGET, or clean a committed journal")
    p.add_argument("target", type=Path,
                   help="target tree that may hold a pending journal")
    p.add_argument("--report", type=Path, help="also write JSON report here")

    args = parser.parse_args(argv)
    try:
        if args.command == "manifest":
            manifest = build_manifest(args.root, args.lane, args.owner,
                                      args.reviewer, args.allow,
                                      args.test_command or None)
            out = args.root / MANIFEST_NAME
            out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8")
            print(f"wrote {out}: lane {args.lane}, {len(manifest['files'])} files")
            return 0
        if args.command == "pack":
            names = pack(args.root, args.zip_path)
            print(f"wrote {args.zip_path}: {len(names)} entries, "
                  f"{args.zip_path.stat().st_size} bytes, "
                  f"sha256 {sha256_file(args.zip_path)}")
            return 0
        if args.command == "recover":
            recovery = recover(args.target)
            for check in recovery.checks:
                print(f"{check.status:7} {check.name}: {check.detail}")
            print(f"OVERALL {recovery.overall}  "
                  f"recovered={len(recovery.applied)}  "
                  f"target={args.target}")
            if args.report:
                args.report.write_text(
                    json.dumps(recovery.as_dict(), ensure_ascii=False,
                               indent=2) + "\n",
                    encoding="utf-8")
                print(f"report written to {args.report}")
            return {PASS: 0, FAIL: 1, NOT_RUN: 2}[recovery.overall]
        if args.command == "sync-tree-manifest":
            sync = sync_tree_manifest(args.tree, args.manifest,
                                      check_only=args.check)
            for check in sync.checks:
                print(f"{check.status:7} {check.name}: {check.detail}")
            print(f"OVERALL {sync.overall}  tree={args.tree}")
            if args.report:
                args.report.write_text(
                    json.dumps(sync.as_dict(), ensure_ascii=False,
                               indent=2) + "\n",
                    encoding="utf-8")
                print(f"report written to {args.report}")
            return {PASS: 0, FAIL: 1, NOT_RUN: 2}[sync.overall]
        if args.command in ("verify-multi", "verify-all-lanes"):
            if args.command == "verify-all-lanes":
                multi = verify_all_lanes(
                    args.root, args.staging_dir, args.apply_to,
                    not args.no_tests, args.timeout,
                    args.force_overwrite, args.allow_not_run_apply,
                    sync_tree=args.sync_tree_manifest,
                    tree_manifest_path=args.tree_manifest)
            else:
                multi = verify_multi(args.sources, args.staging_dir,
                                     args.apply_to, not args.no_tests,
                                     args.timeout, args.force_overwrite,
                                     args.allow_not_run_apply)
            for lane_report in multi.lanes:
                for check in lane_report.checks:
                    print(f"{check.status:7} [{lane_report.lane or '?'}] "
                          f"{check.name}: {check.detail}")
            for check in multi.checks:
                print(f"{check.status:7} {check.name}: {check.detail}")
            print(f"OVERALL {multi.overall}  deliveries={len(multi.lanes)}"
                  f"  applied={len(multi.applied)}"
                  f"  rolled_back={multi.rolled_back}")
            if args.report:
                args.report.write_text(
                    json.dumps(multi.as_dict(), ensure_ascii=False,
                               indent=2) + "\n",
                    encoding="utf-8")
                print(f"report written to {args.report}")
            return {PASS: 0, FAIL: 1, NOT_RUN: 2}[multi.overall]
        report = verify(args.source, args.staging_dir, args.apply_to,
                        not args.no_tests, args.timeout, args.force_overwrite,
                        args.allow_not_run_apply)
        for check in report.checks:
            print(f"{check.status:7} {check.name}: {check.detail}")
        print(f"OVERALL {report.overall}  lane={report.lane or '?'}  "
              f"source={report.source}")
        if args.report:
            args.report.write_text(
                json.dumps(report.as_dict(), ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8")
            print(f"report written to {args.report}")
        return {PASS: 0, FAIL: 1, NOT_RUN: 2}[report.overall]
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
