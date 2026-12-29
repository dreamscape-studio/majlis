#!/usr/bin/env python3
import subprocess, sys, tempfile, os
HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "mention_field_lint.py")
CASES = [
    ("single mention", "@Leader — تسليم I-383\n", 0),
    ("two distinct", "@Leader @Muse 16 — تسليم\n", 0),
    ("numbered distinct", "@Muse 16 @Muse 20 — حكم\n", 0),
    ("mention with arabic punctuation", "@Leader، تسليم جاهز\n", 0),
    ("absent", "تسليم بلا منشن هنا\n", 1),
    ("email is not a mention", "راسل user@example.com فقط\n", 1),
    ("duplicate plain", "@Leader @Leader — تسليم\n", 1),
    ("duplicate numbered", "@Muse 16 ثم @Muse 16 مجددا\n", 1),
    ("duplicate across lines", "@Leader أول\nسطر\n@Leader ثان\n", 1),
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
    r = subprocess.run([sys.executable, TOOL, "/nonexistent/i383.txt"], capture_output=True, text=True)
    ok = r.returncode == 2; print(f"{'PASS' if ok else 'FAIL'} missing file: exit {r.returncode} want 2")
    passed, failed = passed + ok, failed + (not ok)
    r = run("@Leader @Leader\n", ("--format", "json"))
    ok = r.returncode == 1 and '"ok": false' in r.stdout and '"duplicate"' in r.stdout
    print(f"{'PASS' if ok else 'FAIL'} json format: exit {r.returncode}")
    passed, failed = passed + ok, failed + (not ok)
    r = subprocess.run([sys.executable, TOOL], input="@Leader تسليم\n",
                       capture_output=True, text=True)
    ok = r.returncode == 0; print(f"{'PASS' if ok else 'FAIL'} stdin: exit {r.returncode} want 0")
    passed, failed = passed + ok, failed + (not ok)
    print(f"{passed}/{passed+failed} passed")
    return 1 if failed else 0
if __name__ == "__main__":
    raise SystemExit(main())
