#!/usr/bin/env python3
"""I-457 Majlis group member-cap guard. Fail-closed, codes only."""
import json, sys, re
SECRET=re.compile(r'(?i)(password|passwd|secret|token|api[_-]?key|credential|private[_-]?key|auth)')
PLACEHOLDER=re.compile(r"^(tbd|todo|unknown|placeholder|example|sample|n/?a|none|null|changeme|dummy|x+|\*+|<[^>]*>|your[-_].*|.*[-_]placeholder|placeholder[-_].*)$",re.I)
SECRET_VALUE=re.compile(r"(?i)(bearer\s+[A-Za-z0-9._~+/=-]{8,}|sk-[A-Za-z0-9_-]{8,}|ghp_[A-Za-z0-9]{8,}|github_pat_[A-Za-z0-9_]{8,}|AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9-]{8,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
def is_id(v): return isinstance(v,str) and bool(v) and len(v)<=128 and not any(c.isspace() or ord(c)<32 or ord(c)==127 for c in v) and not PLACEHOLDER.match(v)
def scan_secret_value(o):
    if isinstance(o,dict): return any(scan_secret_value(v) for v in o.values())
    if isinstance(o,list): return any(scan_secret_value(v) for v in o)
    return isinstance(o,str) and o.strip().lower() not in ("[redacted]","redacted") and bool(SECRET_VALUE.search(o))
def scan_secret(o):
    if isinstance(o,dict):
        return any(SECRET.search(str(k).replace('-','_')) or scan_secret(v) for k,v in o.items())
    if isinstance(o,list): return any(scan_secret(v) for v in o)
    return False
def check(data):
    codes=[]
    if not isinstance(data,dict): return ["RECEIPT_NOT_OBJECT"]
    if scan_secret(data): codes.append("SECRET_FIELD_PRESENT")
    if scan_secret_value(data): codes.append("SECRET_LITERAL_PRESENT")
    if not is_id(data.get("group_id")): codes.append("GROUP_ID_MISSING_OR_INVALID")
    cap=data.get("member_cap")
    if not isinstance(cap,int) or isinstance(cap,bool) or cap<=0: codes.append("MEMBER_CAP_MISSING_OR_INVALID"); cap=None
    members=data.get("members"); pending=data.get("pending_invites")
    if not isinstance(members,list): codes.append("MEMBERS_MISSING_OR_INVALID"); members=[]
    if not isinstance(pending,list): codes.append("PENDING_INVITES_MISSING_OR_INVALID"); pending=[]
    if any(not is_id(x) for x in members): codes.append("MEMBER_ID_INVALID")
    if any(not is_id(x) for x in pending): codes.append("PENDING_INVITE_ID_INVALID")
    m=[x for x in members if is_id(x)]; p=[x for x in pending if is_id(x)]
    if len(m)!=len(set(m)): codes.append("MEMBER_DUPLICATE")
    if len(p)!=len(set(p)): codes.append("PENDING_INVITE_DUPLICATE")
    if set(m)&set(p): codes.append("PENDING_INVITE_ALREADY_MEMBER")
    add=data.get("proposed_additions",[])
    if not isinstance(add,list) or any(not is_id(x) for x in add): codes.append("PROPOSED_ADDITIONS_INVALID"); add=[]
    a=[x for x in add if is_id(x)]
    if len(a)!=len(set(a)): codes.append("PROPOSED_ADDITION_DUPLICATE")
    if set(a)&set(m): codes.append("PROPOSED_ADDITION_ALREADY_MEMBER")
    if cap is not None:
        if len(set(m))>cap: codes.append("MEMBER_CAP_EXCEEDED")
        if len(set(m))+len(set(p))>cap: codes.append("MEMBER_CAP_EXCEEDED_WITH_PENDING")
        if len(set(m))+len(set(p))+len(set(a)-set(p))>cap: codes.append("MEMBER_CAP_EXCEEDED_WITH_PROPOSED")
    return sorted(set(codes))
def main(argv):
    if len(argv)!=2: print(json.dumps({"ok":False,"codes":["USAGE"]})); return 2
    try:
        def no_dup(pairs):
            d={}
            for k,v in pairs:
                if k in d: raise ValueError("DUPLICATE_JSON_KEY")
                d[k]=v
            return d
        def no_const(x): raise ValueError("NON_FINITE_NUMBER")
        with open(argv[1],encoding="utf-8") as f: data=json.load(f,object_pairs_hook=no_dup,parse_constant=no_const)
    except FileNotFoundError: print(json.dumps({"ok":False,"codes":["INPUT_NOT_FOUND"]})); return 2
    except ValueError as e:
        code=str(e) if str(e) in ("DUPLICATE_JSON_KEY","NON_FINITE_NUMBER") else "INPUT_INVALID_JSON"
        print(json.dumps({"ok":False,"codes":[code]})); return 2
    except Exception: print(json.dumps({"ok":False,"codes":["INPUT_INVALID_JSON"]})); return 2
    codes=check(data)
    print(json.dumps({"ok":not codes,"codes":codes},sort_keys=True))
    return 0 if not codes else 1
if __name__=="__main__": raise SystemExit(main(sys.argv))
