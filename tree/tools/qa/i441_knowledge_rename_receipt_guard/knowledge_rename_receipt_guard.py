#!/usr/bin/env python3
"""Read-only guard for the Knowledge rename receipt contract (I-441).

Input: one JSON object {"renames": [...]} (also "receipts", a bare list,
or a single receipt). Each receipt must carry an actor, an explicit
non-wildcard scope, explicit non-pattern old and new names (old != new),
an ISO-8601 timestamp WITH timezone, and a declared state. Literal
secrets anywhere (named fields at any depth after key normalisation, or
Bearer/sk-/ghp_ patterns in any string) fail closed and are never
printed; declared placeholders are allowed. This guard only checks the
receipt; it never renames any file.
Exit 0 clean, 1 findings, 2 usage/input error. Output is codes only.
"""
import json, re, sys
from datetime import datetime

SECRET_FIELDS={"token","secret","apikey","password","passwd","privatekey","accesstoken"}
PLACEHOLDERS={"","redacted","[redacted]","<redacted>"}
PATTERNS=[re.compile(r"Bearer\s+(?!<|\[)[A-Za-z0-9._\-]{8,}"),
          re.compile(r"\bsk-[A-Za-z0-9]{8,}"),
          re.compile(r"\bghp_[A-Za-z0-9]{8,}"),
          re.compile(r"(?i)(token|secret|password|passwd|api[_-]?key|private[_-]?key)\s*[:=]\s*[\"']?[^\s\"',}\]]+")]
WILDCARD={"*","all","everything","wildcard","any","full","complete"}
DECLARED_STATES={"renamed","pending","failed","rolled_back"}

def is_placeholder(v):
    return isinstance(v,str) and (v.strip().lower() in PLACEHOLDERS
        or (v.strip().startswith("${") and v.strip().endswith("}"))
        or (v.strip().startswith("<") and v.strip().endswith(">")))

def scan(node,findings,i):
    if isinstance(node,dict):
        for k,v in node.items():
            key=re.sub(r"[^a-z0-9]","",k.lower())
            if key in SECRET_FIELDS and isinstance(v,str) and not is_placeholder(v):
                findings.append((i,"SECRET_LITERAL"))
            else: scan(v,findings,i)
    elif isinstance(node,list):
        for v in node: scan(v,findings,i)
    elif isinstance(node,str) and not is_placeholder(node):
        if any(p.search(node) for p in PATTERNS):
            findings.append((i,"SECRET_LITERAL"))

def nonempty(v):
    if isinstance(v,str): return bool(v.strip())
    if isinstance(v,(list,tuple)): return any(nonempty(x) for x in v)
    return v is not None and v is not False

def first(r,*keys):
    for k in keys:
        if k in r: return r[k]
    return None

def ts_code(v):
    if not isinstance(v,str) or not v.strip(): return "MISSING_TIMESTAMP"
    try: dt=datetime.fromisoformat(v.strip().replace("Z","+00:00").replace("z","+00:00"))
    except ValueError: return "INVALID_TIMESTAMP"
    if dt.tzinfo is None or dt.utcoffset() is None: return "INVALID_TIMESTAMP"
    return None

def not_explicit(v):
    return isinstance(v,str) and (v.strip().lower() in WILDCARD
        or any(c in v for c in "*?[]"))

def items(data):
    if isinstance(data,dict):
        for k in ("renames","receipts","rename_receipts"):
            if k in data: return data[k]
        return [data]
    return data

def check(data):
    findings=[]; rows=items(data)
    if not isinstance(rows,list) or not rows: return [(0,"RENAME_RECEIPT_EMPTY")]
    for i,r in enumerate(rows):
        if not isinstance(r,dict):
            findings.append((i,"RENAME_RECEIPT_INVALID")); continue
        scan(r,findings,i)
        if not nonempty(first(r,"actor","renamed_by","created_by")):
            findings.append((i,"RENAME_WITHOUT_ACTOR"))
        scope=first(r,"scope","rename_scope")
        if not nonempty(scope): findings.append((i,"RENAME_WITHOUT_SCOPE"))
        elif not_explicit(scope): findings.append((i,"RENAME_SCOPE_NOT_EXPLICIT"))
        old=first(r,"old_name","previous_name","from_name","from")
        new=first(r,"new_name","to_name","to")
        if not nonempty(old): findings.append((i,"RENAME_WITHOUT_OLD_NAME"))
        elif not_explicit(old): findings.append((i,"RENAME_OLD_NAME_NOT_EXPLICIT"))
        if not nonempty(new): findings.append((i,"RENAME_WITHOUT_NEW_NAME"))
        elif not_explicit(new): findings.append((i,"RENAME_NEW_NAME_NOT_EXPLICIT"))
        if nonempty(old) and nonempty(new) and str(old).strip()==str(new).strip():
            findings.append((i,"RENAME_OLD_EQUALS_NEW"))
        code=ts_code(first(r,"renamed_at","timestamp","created_at"))
        if code: findings.append((i,code))
        state=first(r,"state","status")
        if not nonempty(state): findings.append((i,"RENAME_WITHOUT_STATE"))
        elif not (isinstance(state,str) and state.strip().lower() in DECLARED_STATES):
            findings.append((i,"RENAME_STATE_NOT_DECLARED"))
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
