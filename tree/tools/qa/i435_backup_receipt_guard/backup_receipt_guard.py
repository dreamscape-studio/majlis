#!/usr/bin/env python3
"""Read-only guard for the backup receipt contract (I-435).

Input: one JSON object {"backups": [...]} (also "receipts", a bare list,
or a single receipt). Each receipt must carry an actor, an explicit
(non-wildcard) scope, an ISO-8601 timestamp WITH timezone, and a valid
SHA-256 fingerprint of the backup artifact. Literal secrets anywhere
(named fields at any depth, or Bearer/sk-/ghp_ patterns in any string)
fail closed and are never printed; declared placeholders are allowed.
Exit 0 clean, 1 findings, 2 usage/input error. Output is codes only.
"""
import json, re, sys
from datetime import datetime

SECRET_FIELDS={"token","secret","api_key","api-key","password","passwd","private_key","access_token"}
PLACEHOLDERS={"","redacted","<redacted>"}
PATTERNS=[re.compile(r"Bearer\s+(?!<)[A-Za-z0-9._\-]{8,}"),
          re.compile(r"\bsk-[A-Za-z0-9]{8,}"),
          re.compile(r"\bghp_[A-Za-z0-9]{8,}"),
          re.compile(r"(?i)(token|secret|password|passwd|api[_-]?key|private[_-]?key)\s*[:=]\s*[\"']?[^\s\"',}\]]+")]
FINGERPRINT=re.compile(r"^(sha256:)?[0-9a-fA-F]{64}$")
WILDCARD={"*","all","everything","wildcard","any","full","complete"}

def is_placeholder(v):
    return isinstance(v,str) and (v.strip().lower() in PLACEHOLDERS
        or (v.strip().startswith("${") and v.strip().endswith("}"))
        or (v.strip().startswith("<") and v.strip().endswith(">")))

def scan(node,findings,i):
    if isinstance(node,dict):
        for k,v in node.items():
            if k.lower() in SECRET_FIELDS and isinstance(v,str) and not is_placeholder(v):
                findings.append((i,"SECRET_LITERAL_IN_BACKUP_RECEIPT"))
            else: scan(v,findings,i)
    elif isinstance(node,list):
        for v in node: scan(v,findings,i)
    elif isinstance(node,str) and not is_placeholder(node):
        if any(p.search(node) for p in PATTERNS):
            findings.append((i,"SECRET_LITERAL_IN_BACKUP_RECEIPT"))

def nonempty(v):
    if isinstance(v,str): return bool(v.strip())
    if isinstance(v,(list,tuple)): return any(nonempty(x) for x in v)
    return v is not None and v is not False

def ts_code(v):
    if not isinstance(v,str) or not v.strip(): return "BACKUP_WITHOUT_TIMESTAMP"
    try: dt=datetime.fromisoformat(v.strip().replace("Z","+00:00").replace("z","+00:00"))
    except ValueError: return "BACKUP_WITHOUT_TIMESTAMP"
    if dt.tzinfo is None or dt.utcoffset() is None: return "BACKUP_TIMESTAMP_WITHOUT_TIMEZONE"
    return None

def items(data):
    if isinstance(data,dict):
        for k in ("backups","receipts","backup_receipts"):
            if k in data: return data[k]
        return [data]
    return data

def check(data):
    findings=[]; rows=items(data)
    if not isinstance(rows,list) or not rows: return [(0,"BACKUP_RECEIPT_EMPTY")]
    for i,r in enumerate(rows):
        if not isinstance(r,dict):
            findings.append((i,"BACKUP_RECEIPT_INVALID")); continue
        scan(r,findings,i)
        if not nonempty(r.get("actor",r.get("backed_up_by",r.get("created_by")))):
            findings.append((i,"BACKUP_WITHOUT_ACTOR"))
        scope=r.get("scope",r.get("backup_scope"))
        if not nonempty(scope): findings.append((i,"BACKUP_WITHOUT_SCOPE"))
        elif isinstance(scope,str) and scope.strip().lower() in WILDCARD:
            findings.append((i,"BACKUP_SCOPE_NOT_EXPLICIT"))
        code=ts_code(r.get("backed_up_at",r.get("created_at",r.get("timestamp"))))
        if code: findings.append((i,code))
        fp=r.get("sha256",r.get("fingerprint",r.get("artifact_sha256",r.get("backup_sha256"))))
        if not (isinstance(fp,str) and FINGERPRINT.match(fp.strip())):
            findings.append((i,"BACKUP_WITHOUT_VALID_FINGERPRINT"))
    return findings

def main(argv):
    if len(argv)!=2:
        print(json.dumps({"violations":["USAGE"]})); return 2
    try: data=json.loads(open(argv[1],encoding="utf-8").read())
    except Exception:
        print(json.dumps({"violations":["INPUT_UNREADABLE"]})); return 2
    codes=sorted({c for _,c in check(data)})
    print(json.dumps({"violations":codes}))
    return 1 if codes else 0

if __name__=="__main__": raise SystemExit(main(sys.argv))
