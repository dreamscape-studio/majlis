#!/usr/bin/env python3
import subprocess, sys, tempfile, os
HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "digit_mix_lint.py")
CASES = [
    ("pure western", "seq 20715 unread 9\n", 0),
    ("pure eastern", "العدد ٢٠٧١٥ وغير المقروء ٩\n", 0),
    ("pure extended eastern", "عدد ۲۰۷۱۵\n", 0),
    ("separate values both scripts", "من ١٢٣ إلى 456\n", 0),
    ("mixed in one value", "العدد ١٢3\n", 1),
    ("mixed reversed", "العدد 12٣\n", 1),
    ("mixed across separator", "النسبة ١.2\n", 1),
    ("mixed date-like", "التاريخ ٢٠٢٦-12-28\n", 1),
    ("pure eastern date-like", "التاريخ ٢٠٢٦-١٢-٢٨\n", 0),
    ("empty", "", 2),
    ("whitespace only", "  \n", 2),
]
def run(data, args=()):
    with tempfile.NamedTemporaryFile("wb", delete=False) as fh:
        fh.write(data if isinstance(data, bytes) else data.encode()); path = fh.name
    try:
        return subprocess.run([sys.executable, TOOL, *args, path],
                              capture_output=True, text=True)
    finally:
        os.unlink(path)
def main():
    passed = failed = 0
    for name, data, want in CASES:
        r = run(data)
        ok = r.returncode == want
        print(f"{'PASS' if ok else 'FAIL'} {name}: exit {r.returncode} want {want}")
        passed, failed = passed + ok, failed + (not ok)
    r = run(b"\xff\xfe\x00bad")
    ok = r.returncode == 2; print(f"{'PASS' if ok else 'FAIL'} non-utf8: exit {r.returncode} want 2")
    passed, failed = passed + ok, failed + (not ok)
    r = subprocess.run([sys.executable, TOOL, "/nonexistent/i366.txt"], capture_output=True, text=True)
    ok = r.returncode == 2; print(f"{'PASS' if ok else 'FAIL'} missing file: exit {r.returncode} want 2")
    passed, failed = passed + ok, failed + (not ok)
    r = run("قيمة ٤5\n", ("--format", "json"))
    ok = r.returncode == 1 and '"ok": false' in r.stdout
    print(f"{'PASS' if ok else 'FAIL'} json format: exit {r.returncode}")
    passed, failed = passed + ok, failed + (not ok)
    print(f"{passed}/{passed+failed} passed")
    return 1 if failed else 0
if __name__ == "__main__":
    raise SystemExit(main())
