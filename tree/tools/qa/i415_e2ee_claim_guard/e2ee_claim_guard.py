"""I-415 guard: E2EE claims. Read-only, stdlib only.

An end-to-end-encryption claim is accepted only with a named protocol
and version, test evidence, and explicit key-change behaviour; any
missing piece fails closed. No literal secret/key in the evidence.
Output is codes only; input text/secrets are never echoed.
Exit 0 clean, 1 findings, 2 unreadable/empty/non-UTF-8 (fail closed).
"""
import argparse, json, re, sys
from pathlib import Path

CLAIM = re.compile(r"(?i)\bE2EE\b|end[- ]to[- ]end\s+encrypt|تشفير\s*(طرفي|من\s*الطرف)")
PROTOCOL = re.compile(r"(?im)^\s*protocol\s*[:=]\s*([A-Za-z][\w .+-]*?)\s*$")
VERSION = re.compile(r"(?im)^\s*(?:protocol[_ ]?)?version\s*[:=]\s*v?(\d+\.\d+(?:\.\d+)?)\s*$")
EVIDENCE = re.compile(r"(?im)^\s*(?:test[_ ]?)?evidence\s*[:=]\s*(.+)$")
KEYCHANGE = re.compile(r"(?im)^\s*key[_ ]?change\s*[:=]\s*(.+)$")
KEYCHANGE_OK = re.compile(r"(?i)warn|block|re-?verif|fingerprint|safety number|تحذير|حظر|إعادة\s*تحقق|بصمة")
SECRET = re.compile(r'(?i)(private[_-]?key|api[_-]?key|secret|token|password)\s*[:=]\s*"?([^\s"]+)')
SAFE = re.compile(r"^(\$\{.*\}|<.*>|REDACTED|CHANGE_ME|placeholder)$", re.I)

def check(text):
    codes = []
    for m in SECRET.finditer(text):
        if not SAFE.match(m.group(2)):
            codes.append("PLAINTEXT_SECRET_IN_EVIDENCE"); break
    if not CLAIM.search(text):
        return codes
    if not PROTOCOL.search(text):
        codes.append("E2EE_WITHOUT_PROTOCOL")
    if not VERSION.search(text):
        codes.append("E2EE_WITHOUT_VERSION")
    ev = EVIDENCE.search(text)
    if not ev or not re.search(r"(?i)test|اختبار", ev.group(1)):
        codes.append("E2EE_WITHOUT_TEST_EVIDENCE")
    kc = KEYCHANGE.search(text)
    if not kc or not KEYCHANGE_OK.search(kc.group(1)):
        codes.append("E2EE_WITHOUT_KEY_CHANGE_BEHAVIOR")
    return codes

def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("path"); a = ap.parse_args(argv)
    try:
        raw = Path(a.path).read_bytes()
        if not raw.strip(): raise ValueError
        text = raw.decode("utf-8")
    except Exception:
        print(json.dumps({"violations": ["INPUT_UNREADABLE"]})); return 2
    codes = check(text)
    print(json.dumps({"violations": codes}))
    return 1 if codes else 0

if __name__ == "__main__":
    sys.exit(main())
