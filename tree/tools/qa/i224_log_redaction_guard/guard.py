"""I-224 log redaction guard (fail-closed, stdlib only, no network).

Scans given log texts for leaked tokens/keys/emails. Findings never echo
the matched secret: only rule, source, line and column are reported.
Exit codes: 0 clean, 1 findings, 2 invalid input.
"""
import json, re, sys
from pathlib import Path

MAX_BYTES = 1024 * 1024
MAX_SOURCES = 200
PLACEHOLDERS = {"[redacted]", "<redacted>", "***", "****", "redacted",
                "null", "none", "undefined", "${token}", "{{token}}"}

class InvalidInput(Exception):
    pass

def _is_placeholder(value):
    v = value.strip().strip("\"'").strip("[]<>").lower()
    return v in PLACEHOLDERS or set(v) <= {"*", "x", "•"} and len(v) >= 3

# (rule, regex, group holding the secret value or None)
PATTERNS = [
    ("PRIVATE_KEY_BLOCK", re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----"), None),
    ("EMAIL", re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}"), None),
    ("BEARER_TOKEN", re.compile(r"(?i)\bBearer\s+[\"']?([A-Za-z0-9._~+/=\-\[\]<>]{8,})[\"']?"), 1),
    ("BASIC_AUTH", re.compile(r"(?i)\bBasic\s+[\"']?([A-Za-z0-9+/=\[\]<>]{8,})[\"']?"), 1),
    ("URL_CREDENTIALS", re.compile(r"[a-z][a-z0-9+.\-]*://[^\s/:@]+:([^\s/@]+)@"), 1),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{4,}\b"), None),
    ("AWS_ACCESS_KEY", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"), None),
    ("OPENAI_STYLE_KEY", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_\-]{16,}\b"), None),
    ("GITHUB_TOKEN", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b"), None),
    ("SLACK_TOKEN", re.compile(r"\bxox[baprs]-[A-Za-z0-9\-]{10,}\b"), None),
    ("GOOGLE_API_KEY", re.compile(r"\bAIza[A-Za-z0-9_\-]{20,}\b"), None),
    ("SECRET_ASSIGNMENT", re.compile(
        r"(?i)[\"']?\b(?:api[_-]?key|access[_-]?token|refresh[_-]?token|auth[_-]?token|"
        r"client[_-]?secret|password|passwd|secret|token)\b[\"']?\s*[:=]\s*"
        r"(\"[^\"]+\"|'[^']+'|[^\s\"',;}\]]+)"), 1),
    ("QUERY_SECRET", re.compile(
        r"(?i)[?&](?:api[_-]?key|access[_-]?token|token|secret|password)=([^&\s\"']+)"), 1),
]

def scan_text(text, source="<text>"):
    if not isinstance(text, str):
        raise InvalidInput(f"{source}: text must be a string")
    if "\x00" in text:
        raise InvalidInput(f"{source}: NUL byte in log text")
    if len(text.encode("utf-8")) > MAX_BYTES:
        raise InvalidInput(f"{source}: exceeds {MAX_BYTES} bytes")
    findings = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for rule, rx, group in PATTERNS:
            for m in rx.finditer(line):
                if group is not None and _is_placeholder(m.group(group)):
                    continue
                findings.append({"rule": rule, "source": source,
                                 "line": lineno, "column": m.start() + 1})
    # de-duplicate identical positions (e.g. assignment + query overlap)
    seen, out = set(), []
    for f in findings:
        key = (f["rule"], f["source"], f["line"], f["column"])
        if key not in seen:
            seen.add(key); out.append(f)
    return out

def scan_sources(sources):
    """sources: list of (name, text). Fail-closed on shape problems."""
    if not isinstance(sources, list) or not sources:
        raise InvalidInput("no log sources given")
    if len(sources) > MAX_SOURCES:
        raise InvalidInput(f"more than {MAX_SOURCES} sources")
    names = set(); findings = []
    for name, text in sources:
        if not isinstance(name, str) or not name.strip():
            raise InvalidInput("source name must be a non-empty string")
        if name in names:
            raise InvalidInput(f"duplicate source name: {name}")
        names.add(name)
        findings.extend(scan_text(text, name))
    return findings

def _reject_dupes(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise InvalidInput(f"duplicate JSON key: {k}")
        obj[k] = v
    return obj

def load_json_manifest(raw):
    try:
        data = json.loads(raw, object_pairs_hook=_reject_dupes)
    except InvalidInput:
        raise
    except Exception as e:
        raise InvalidInput(f"invalid JSON manifest: {e.__class__.__name__}")
    if not isinstance(data, dict) or set(data) != {"logs"}:
        raise InvalidInput('manifest must be exactly {"logs": [...]}')
    logs = data["logs"]
    if not isinstance(logs, list):
        raise InvalidInput("logs must be a list")
    sources = []
    for entry in logs:
        if not isinstance(entry, dict) or set(entry) != {"name", "text"}:
            raise InvalidInput('each log must be exactly {"name", "text"}')
        sources.append((entry["name"], entry["text"]))
    return sources

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        if argv == ["--stdin"]:
            raw = sys.stdin.buffer.read(MAX_BYTES + 1)
            if len(raw) > MAX_BYTES:
                raise InvalidInput("stdin exceeds size limit")
            sources = [("<stdin>", raw.decode("utf-8"))]
        elif len(argv) == 2 and argv[0] == "--json":
            raw = Path(argv[1]).read_bytes()
            if len(raw) > MAX_BYTES:
                raise InvalidInput("manifest exceeds size limit")
            sources = load_json_manifest(raw.decode("utf-8"))
        elif argv and not any(a.startswith("-") for a in argv):
            sources = []
            for a in argv:
                raw = Path(a).read_bytes()
                if len(raw) > MAX_BYTES:
                    raise InvalidInput(f"{a}: exceeds size limit")
                sources.append((a, raw.decode("utf-8")))
        else:
            raise InvalidInput("usage: guard.py <logfile>... | --stdin | --json <manifest>")
        findings = scan_sources(sources)
    except InvalidInput as e:
        print(json.dumps({"status": "INVALID_INPUT", "error": str(e)}))
        return 2
    except (OSError, UnicodeDecodeError) as e:
        print(json.dumps({"status": "INVALID_INPUT", "error": e.__class__.__name__}))
        return 2
    if findings:
        print(json.dumps({"status": "LEAKS_FOUND", "findings": findings}))
        return 1
    print(json.dumps({"status": "CLEAN", "findings": []}))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
