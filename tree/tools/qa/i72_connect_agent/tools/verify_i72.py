"""Static + mirror-parity verification for I-72 (run from package root)."""
import hashlib
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
checks = []


def check(name, ok):
    checks.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name)


machine = (ROOT / "app/lib/features/connect_agent/agent_connection_machine.dart").read_text(encoding="utf-8")
panel = (ROOT / "app/lib/features/connect_agent/agent_connection_panel.dart").read_text(encoding="utf-8")
mirror = (ROOT / "tools/agent_connection_mirror.py").read_text(encoding="utf-8")

for state in ["disconnected", "connecting", "verifying", "connected",
              "disconnecting", "reconnecting", "failed"]:
    check(f"state {state} in Dart and mirror", state in machine and state in mirror)
for failure in ["verificationRejected", "verificationExpired", "interrupted"]:
    check(f"failure {failure} in Dart and mirror", failure in machine and failure in mirror)
check("machine has no imports", "import " not in machine)
check("generation stale guard in Dart", "generation != _generation" in machine)
check("backoff table parity", "[1, 2, 4, 8, 16, 30, 60]" in machine.replace("<int>", "") and "[1, 2, 4, 8, 16, 30, 60]" in mirror)
check("max reconnect parity", "maxReconnectAttempts = 5" in machine and "MAX_RECONNECT_ATTEMPTS = 5" in mirror)
check("panel RTL + navy/gold", "TextDirection.rtl" in panel and "0xFF0B1F3A" in panel and "0xFFC9A227" in panel)
check("panel buttons gated by machine guards",
      all(k in panel for k in ["canConnect", "canReconnect", "canDisconnect"]))
check("no secret-like identifiers",
      not any(k in (machine + panel).lower() for k in ["api_key", "password", "bearer ", "secret ="]))

manifest_path = ROOT / "manifest.json"
if manifest_path.exists():
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    bad = []
    for entry in manifest["files"]:
        data = (ROOT / entry["path"]).read_bytes()
        if len(data) != entry["bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
            bad.append(entry["path"])
    check(f"manifest {len(manifest['files'])} files match", not bad)

result = subprocess.run(
    [sys.executable, "-m", "unittest", "test_agent_connection_mirror"],
    cwd=ROOT / "tools", capture_output=True, text=True)
check("mirror probe tests pass", result.returncode == 0)
print(result.stderr.strip().splitlines()[-1] if result.stderr.strip() else "")

passed = sum(1 for _, ok in checks if ok)
print(f"{passed}/{len(checks)} checks passed")
sys.exit(0 if passed == len(checks) else 1)
