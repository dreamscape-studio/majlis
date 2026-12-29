#!/usr/bin/env python3
"""Validate a Knowledge import receipt. Receipt only; imports nothing."""
import json, re, sys
from datetime import datetime
from pathlib import Path
SECRET_KEYS={"secret","token","password","passwd","pwd","passphrase","apikey","privatekey","accesstoken","authtoken","refreshtoken","sessiontoken","authorization","credential","clientsecret"}
PLACEHOLDERS={"","<redacted>","[redacted]","redacted","<placeholder>","placeholder","***","null","none"}
ALLOWED_STATUS={"imported","pending","failed","rejected","skipped","duplicate"}
ACTOR_PLACEHOLDERS={"tbd","todo","unknown","n/a","na","placeholder","<placeholder>","redacted","<redacted>","[redacted]","none","null","-","?","*"}
def norm(k): return re.sub(r"[^a-z0-9]","",str(k).lower())
def secret_value_present(val):
    if isinstance(val,bool): return False
    if isinstance(val,(int,float)): return True
    if isinstance(val,str): return val.strip().lower() not in PLACEHOLDERS
    if isinstance(val,list): return any(secret_value_present(x) for x in val)
    if isinstance(val,dict): return any(secret_value_present(x) for x in val.values())
    return False
def has_secret(v):
    if isinstance(v,dict):
        for k,val in v.items():
            if norm(k) in SECRET_KEYS and secret_value_present(val):
                return True
            if has_secret(val): return True
    elif isinstance(v,list):
        return any(has_secret(x) for x in v)
    elif isinstance(v,str):
        return bool(re.search(r"(?i)(bearer\s+[A-Za-z0-9._-]{8,}|sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})",v))
    return False
def explicit(v):
    return isinstance(v,str) and bool(v.strip()) and "*" not in v and "?" not in v and not v.strip().endswith(":")
def check(r):
    codes=[]
    if not isinstance(r,dict): return ["IMPORT_RECEIPT_NOT_OBJECT"]
    actor=str(r.get("actor") or "").strip()
    if not actor: codes.append("IMPORT_WITHOUT_ACTOR")
    elif actor.lower() in ACTOR_PLACEHOLDERS: codes.append("IMPORT_ACTOR_PLACEHOLDER")
    scope=r.get("scope")
    if not str(scope or "").strip(): codes.append("IMPORT_WITHOUT_SCOPE")
    elif not explicit(scope) or str(scope).strip().lower() in {"all","*","knowledge:*"}: codes.append("IMPORT_SCOPE_NOT_EXPLICIT")
    if not str(r.get("source") or "").strip(): codes.append("IMPORT_WITHOUT_SOURCE")
    fn=r.get("filename") or r.get("file_name") or r.get("file")
    if not str(fn or "").strip(): codes.append("IMPORT_WITHOUT_FILENAME")
    elif not explicit(fn) or "/" in str(fn) or "\\" in str(fn): codes.append("IMPORT_FILENAME_NOT_EXPLICIT")
    fp=r.get("fingerprint") or r.get("sha256") or ""
    if not re.fullmatch(r"[0-9a-fA-F]{64}",str(fp).strip()): codes.append("IMPORT_FINGERPRINT_INVALID")
    ts=r.get("timestamp") or r.get("imported_at") or ""
    if not str(ts).strip(): codes.append("IMPORT_WITHOUT_TIMESTAMP")
    elif not re.search(r"(Z|[+-]\d{2}:?\d{2})$",str(ts).strip()): codes.append("IMPORT_TIMESTAMP_WITHOUT_ZONE")
    else:
        try:
            parsed=datetime.fromisoformat(str(ts).strip().replace("Z","+00:00"))
            if parsed.tzinfo is None: codes.append("IMPORT_TIMESTAMP_WITHOUT_ZONE")
        except ValueError:
            codes.append("IMPORT_TIMESTAMP_INVALID")
    if not str(r.get("status") or "").strip(): codes.append("IMPORT_WITHOUT_STATUS")
    elif str(r.get("status")).strip().lower() not in ALLOWED_STATUS: codes.append("IMPORT_STATUS_NOT_DECLARED")
    if has_secret(r): codes.append("SECRET_LITERAL_IN_IMPORT_RECEIPT")
    return codes
class DuplicateJSONKey(ValueError): pass
def loads_strict(text):
    def hook(pairs):
        obj={}
        for k,val in pairs:
            if k in obj: raise DuplicateJSONKey(k)
            obj[k]=val
        return obj
    return json.loads(text,object_pairs_hook=hook)
def main(argv):
    if len(argv)!=2:
        print("usage: knowledge_import_receipt_guard.py <receipt.json>"); return 2
    p=Path(argv[1])
    if not p.is_file():
        print("IMPORT_RECEIPT_ABSENT"); return 2
    try: data=loads_strict(p.read_text(encoding="utf-8"))
    except DuplicateJSONKey:
        print("DUPLICATE_JSON_KEY"); return 1
    except Exception:
        print("IMPORT_RECEIPT_INVALID_JSON"); return 1
    codes=check(data)
    if codes:
        print("\n".join(codes)); return 1
    print("IMPORT_RECEIPT_OK"); return 0
if __name__=="__main__": raise SystemExit(main(sys.argv))
