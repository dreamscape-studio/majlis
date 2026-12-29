#!/usr/bin/env python3
"""I-470 Majlis conversation-export redaction guard: receipts only, no export."""
import json, re, sys
FORMATS={"json","txt","html"}
PLACEHOLDER=re.compile(r"^(tbd|todo|none|null|unknown|placeholder|example|test|xxx+|\*+|-+)$",re.I)
SECRET=re.compile(r"(bearer\s+[A-Za-z0-9._\-]{8,}|sk-[A-Za-z0-9]{8,}|ghp_[A-Za-z0-9]{8,}|AKIA[0-9A-Z]{12,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|(password|passwd|api[_-]?key|secret|token)\s*[:=]\s*\S+)",re.I)
SHA=re.compile(r"^[0-9a-f]{64}$")
FIELDS={"id","conversation_id","requested_by","format","message_count","redacted_count","secret_scan","includes_attachments","attachment_count","created_at","expires_at","checksum_sha256"}
MAX_RETENTION=30*86400
def is_int(v): return isinstance(v,int) and not isinstance(v,bool)
def bad_id(v): return not isinstance(v,str) or not v.strip() or v!=v.strip() or PLACEHOLDER.match(v) or len(v)>128
def scan_secret(v):
    if isinstance(v,str): return bool(SECRET.search(v))
    if isinstance(v,list): return any(scan_secret(x) for x in v)
    if isinstance(v,dict): return any(scan_secret(k) or scan_secret(x) for k,x in v.items())
    return False
def check(data):
    v=[]
    if not isinstance(data,dict): return ["not_object"]
    if set(data)-{"max_messages","exports"}: v.append("unknown_top_field")
    cap=data.get("max_messages")
    if not is_int(cap) or cap<=0: v.append("cap_invalid"); cap=None
    ex=data.get("exports")
    if not isinstance(ex,list) or not ex: return v+["exports_empty"]
    seen=set()
    for e in ex:
        if not isinstance(e,dict): v.append("receipt_not_object"); continue
        if set(e)!=FIELDS: v.append("fields_invalid")
        if scan_secret(e): v.append("literal_secret")
        for f in ("id","conversation_id","requested_by"):
            if bad_id(e.get(f)): v.append(f+"_invalid")
        if isinstance(e.get("id"),str):
            if e["id"] in seen: v.append("duplicate_id")
            seen.add(e["id"])
        if e.get("format") not in FORMATS: v.append("format_invalid")
        mc,rc,ac=e.get("message_count"),e.get("redacted_count"),e.get("attachment_count")
        for name,val in (("message_count",mc),("redacted_count",rc),("attachment_count",ac)):
            if not is_int(val) or val<0: v.append(name+"_invalid")
        if is_int(mc) and cap is not None and mc>cap: v.append("over_cap")
        if is_int(mc) and is_int(rc) and rc>mc: v.append("redacted_over_total")
        if e.get("secret_scan")!="pass": v.append("secret_scan_not_pass")
        if not isinstance(e.get("includes_attachments"),bool): v.append("includes_attachments_invalid")
        elif not e["includes_attachments"] and is_int(ac) and ac>0: v.append("attachments_excluded_but_counted")
        ca,xa=e.get("created_at"),e.get("expires_at")
        if not is_int(ca) or ca<=0 or not is_int(xa) or xa<=0: v.append("time_invalid")
        elif xa<=ca: v.append("expiry_not_after_creation")
        elif xa-ca>MAX_RETENTION: v.append("retention_over_30d")
        cs=e.get("checksum_sha256")
        if not isinstance(cs,str) or not SHA.match(cs) or len(set(cs))==1: v.append("checksum_invalid")
    return sorted(set(v))
def no_dup(pairs):
    d={}
    for k,val in pairs:
        if k in d: raise ValueError("duplicate key")
        d[k]=val
    return d
def main(argv):
    if len(argv)!=2: print(json.dumps({"ok":False,"error":"usage"})); return 2
    try:
        with open(argv[1],encoding="utf-8") as f:
            data=json.load(f,object_pairs_hook=no_dup,parse_constant=lambda c:(_ for _ in ()).throw(ValueError(c)))
    except Exception:
        print(json.dumps({"ok":False,"error":"unreadable_or_invalid"})); return 2
    v=check(data)
    print(json.dumps({"ok":not v,"violations":v},ensure_ascii=False))
    return 0 if not v else 1
if __name__=="__main__": sys.exit(main(sys.argv))
