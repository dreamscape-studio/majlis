"""Static + mirror-parity verification for I-238 (run from package root)."""
import hashlib, json, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
checks = []
def check(name, ok):
    checks.append((name, bool(ok))); print(("PASS " if ok else "FAIL ") + name)
machine = (ROOT/"app/lib/features/connect_agent/agent_connection_machine.dart").read_text(encoding="utf-8")
mirror = (ROOT/"tools/agent_connection_mirror.py").read_text(encoding="utf-8")
for s in ["disconnected","connecting","verifying","connected","disconnecting","reconnecting","failed"]:
    check(f"state {s} parity", s in machine and s in mirror)
check("machine has no imports", "import " not in machine)
check("R3 backoff parity [1, 2, 4, 8, 16]",
      "[1, 2, 4, 8, 16]" in machine.replace("<int>","") and "[1, 2, 4, 8, 16]" in mirror
      and "30, 60" not in machine and "30, 60" not in mirror)
check("R3 limit 5 parity", "maxReconnectAttempts = 5" in machine and "MAX_RECONNECT_ATTEMPTS = 5" in mirror)
check("R3 no disconnect from failed parity",
      "_state != AgentConnectionState.failed" in machine and "AgentConnectionState.failed,\n        )" in mirror)
check("R1 settled-duplicate markers", machine.count("R1:") >= 4 and mirror.count("R1:") >= 4)
check("R2 failure-exit markers", "R2:" in machine and "R2:" in mirror)
check("no secret-like identifiers",
      not any(k in machine.lower() for k in ["api_key","password","bearer ","secret ="]))
mp = ROOT/"manifest.json"
if mp.exists():
    man = json.loads(mp.read_text(encoding="utf-8")); bad = []
    for e in man["files"]:
        d = (ROOT/e["path"]).read_bytes()
        if len(d) != e["bytes"] or hashlib.sha256(d).hexdigest() != e["sha256"]: bad.append(e["path"])
    check(f"manifest {len(man['files'])} files match", not bad)
r = subprocess.run([sys.executable,"-m","unittest","test_agent_connection_mirror"],
                   cwd=ROOT/"tools", capture_output=True, text=True)
check("mirror probe tests pass", r.returncode == 0)
print(r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "")
passed = sum(1 for _,ok in checks if ok)
print(f"{passed}/{len(checks)} checks passed")
sys.exit(0 if passed == len(checks) else 1)
