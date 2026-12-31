#!/usr/bin/env python3
"""Q2 pre-push gate for Majlis. Fails (exit 1) on:
  1. SBOM drift vs current tree (tree/tools/check_sbom.py, incl. --self-test).
  2. Forbidden tracked filenames (keystore/jks/pem/key/.env/credentials).
  3. Secret-shaped strings in files changed by the commits being pushed
     (git pre-push stdin refs; manual run falls back to HEAD~1..HEAD,
     or the whole HEAD tree when HEAD is a root commit).
No network, no push: this gate only reads. --self-test plants a fake
secret and a forbidden name in memory and requires rejection.
"""
import re, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
# Basename only: QA guard dirs legitimately contain "secret" in their path.
FORBIDDEN = re.compile(r"^(\.env(\..*)?|.*\.(keystore|jks|pem|key)|credentials.*"
                       r"|secrets?\.(json|txt|env|ya?ml))$", re.IGNORECASE)
SECRET = re.compile(
    # Header + real base64 key material; dummy headers in QA tests lack it.
    r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----\s*[A-Za-z0-9+/=]{40,}"
    r"|ghp_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,}"
    r"|AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9-]{10,}"
    r"|sk-[A-Za-z0-9]{32,}")
ALLOW = {".env.example"}  # named in .gitignore as the one permitted env file


def git(*args):
    return subprocess.run(["git", "-C", str(REPO), *args],
                          capture_output=True, text=True)


def scan(names, read):
    errs = []
    for name in names:
        base = name.rsplit("/", 1)[-1]
        if base not in ALLOW and FORBIDDEN.search(base):
            errs.append(f"forbidden tracked file: {name}")
            continue
        try:
            text = read(name)
        except (OSError, UnicodeDecodeError):
            continue  # binary/unreadable: name gate above still applied
        # Documented dummy values (AWS example key, EXAMPLE/SYNTHETIC
        # markers, single-char repeats in QA fixtures) are not secrets.
        hits = [m.group(0) for m in SECRET.finditer(text or "")
                if not re.search(r"EXAMPLE|SYNTHETIC|DUMMY|PLANTED|1234567890", m.group(0))
                and len(set(m.group(0))) > 6]
        if hits:
            errs.append(f"secret-shaped string in: {name}")
    return errs


def pushed_files():
    names = set()
    for line in sys.stdin:
        parts = line.split()
        if len(parts) != 4:
            continue
        _local_ref, local_sha, _remote_ref, remote_sha = parts
        if set(local_sha) == {"0"}:
            continue  # branch deletion
        rng = f"{remote_sha}..{local_sha}" if set(remote_sha) != {"0"} else local_sha
        out = git("diff", "--name-only", rng) if ".." in rng else \
            git("ls-tree", "-r", "--name-only", rng)
        names.update(out.stdout.splitlines())
    if names:
        return sorted(names)
    # Manual run (no stdin refs): last commit, else whole tree.
    if git("rev-parse", "HEAD~1").returncode == 0:
        return git("diff", "--name-only", "HEAD~1..HEAD").stdout.splitlines()
    return git("ls-tree", "-r", "--name-only", "HEAD").stdout.splitlines()


def main():
    if "--self-test" in sys.argv:
        planted = scan(["tree/.env", "tree/app/x.keystore", "tree/docs/ok.md"],
                       lambda n: "ghp_" + "aB3dF6hJ9kM2nP5qR8sT1vW4xY7zA0cE3gH6j" if n.endswith("ok.md") else "")
        clean = scan(["tree/docs/SBOM.md", ".env.example"], lambda n: "no secrets")
        for e in planted:
            print("planted REJECTED:", e)
        ok = len(planted) == 3 and not clean
        print(f"pre_push_gate self-test: {'PASS' if ok else 'FAIL'}")
        return 0 if ok else 1

    errs = []
    for extra in ([], ["--self-test"]):
        r = subprocess.run([sys.executable, str(REPO / "tree/tools/check_sbom.py"), *extra],
                           capture_output=True, text=True)
        print(r.stdout, end="")
        if r.returncode != 0:
            errs.append(f"check_sbom {' '.join(extra) or '(plain)'} failed")
            print(r.stderr, end="", file=sys.stderr)
    tracked = git("ls-files").stdout.splitlines()
    errs += scan(tracked, lambda n: "")  # forbidden names anywhere tracked
    changed = [n for n in pushed_files() if n]
    errs += scan(changed, lambda n: (REPO / n).read_text(errors="strict")
                 if (REPO / n).is_file() else "")
    for e in errs:
        print("FAIL:", e)
    print(f"pre_push_gate: {'PASS' if not errs else 'FAIL'} "
          f"(tracked={len(tracked)} changed-scanned={len(changed)})")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
