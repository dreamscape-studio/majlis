#!/usr/bin/env python3
"""I-471 conversation attachment-limits guard for Majlis (stdlib, read-only).

Input JSON: {"messages":[{id, author, conversation_id, timestamp,
limits:{max_attachments, max_file_bytes, max_total_bytes, allowed_types[]},
attachments:[{id, name, content_type, size_bytes, sha256?}],
declared_attachment_count?, declared_total_bytes?}]}.
Receipts only: nothing is uploaded, downloaded or stored. Fail closed on
undeclared/invalid limits, count/per-file/total overruns, a content type
outside the declared allowlist, an extension that disagrees with the
content type, duplicate/placeholder identifiers, unsafe names, unknown
fields, and type-confused numbers (bool/float/str are never counts).
Output JSON codes only; secrets are never printed.
Exit 0 clean, 1 violations, 2 unreadable/invalid input.
"""
import json, re, sys
from datetime import datetime, timezone

SECRET_KEYS={"apikey","accesskey","accesstoken","authtoken","password","passwd","secret","token","privatekey","credential","credentials"}
SECRET_VAL=re.compile(r"(?i)(bearer\s+\S+|sk-[A-Za-z0-9_-]{8,}|ghp_[A-Za-z0-9]{8,})")
PLACEHOLDERS={"","[redacted]","redacted","***","<redacted>"}
GENERIC={"unknown","anonymous","any","tbd","todo","none","null","placeholder","example","test","user","member","someone","anyone","file","attachment"}
PLACEHOLDER_RE=re.compile(r"(?i)^(user|member|file|attachment|example|test|placeholder|sample|tbd|todo|unknown|none|null|anonymous|any|someone|anyone)([-_ ][a-z0-9]+|\d+)?$|^<[^>]*>$|^\{[^}]*\}$|^x{3,}$")
TYPE_RE=re.compile(r"^[a-z0-9][a-z0-9!#$&^_.+-]*/[a-z0-9][a-z0-9!#$&^_.+-]*$")
EXT_FOR={"image/png":{".png"},"image/jpeg":{".jpg",".jpeg"},"image/gif":{".gif"},
"image/webp":{".webp"},"application/pdf":{".pdf"},"text/plain":{".txt"},
"text/markdown":{".md",".markdown"},"application/zip":{".zip"},
"audio/mpeg":{".mp3"},"video/mp4":{".mp4"}}
EXEC_EXT={".exe",".dll",".so",".dylib",".sh",".bat",".cmd",".ps1",".msi",".dmg",".apk",".jar",".com",".scr"}
TOP_FIELDS={"messages"}
MSG_FIELDS={"id","author","conversation_id","timestamp","limits","attachments","declared_attachment_count","declared_total_bytes"}
LIMIT_FIELDS={"max_attachments","max_file_bytes","max_total_bytes","allowed_types"}
ATT_FIELDS={"id","name","content_type","size_bytes","sha256"}

def norm_key(k): return re.sub(r"[^a-z0-9]","",str(k).lower())
def has_secret(v):
    if isinstance(v,dict):
        for k,val in v.items():
            if norm_key(k) in SECRET_KEYS and isinstance(val,str) and val.strip().lower() not in PLACEHOLDERS:
                return True
            if has_secret(val): return True
    elif isinstance(v,list):
        return any(has_secret(x) for x in v)
    elif isinstance(v,str):
        return bool(SECRET_VAL.search(v))
    return False

def explicit(v):
    if not isinstance(v,str): return False
    s=v.strip()
    return bool(s) and s==v and "?" not in s and s.lower() not in GENERIC and not PLACEHOLDER_RE.match(s)

def is_count(v): return isinstance(v,int) and not isinstance(v,bool)

def check(data, now=None):
    codes=[]
    def add(c):
        if c not in codes: codes.append(c)
    if has_secret(data): add("SECRET_LITERAL")
    if not isinstance(data,dict) or not data:
        return ["ATTACHMENT_MESSAGES_EMPTY"]+([ "SECRET_LITERAL"] if "SECRET_LITERAL" in codes else [])
    if set(data)-TOP_FIELDS: add("UNKNOWN_FIELD")
    messages=data.get("messages")
    if messages is None: add("MISSING_MESSAGES"); return codes
    if not isinstance(messages,list) or not messages: add("ATTACHMENT_MESSAGES_EMPTY"); return codes
    now=now or datetime.now(timezone.utc)
    seen_msg=set()
    for msg in messages:
        if not isinstance(msg,dict): add("MESSAGE_NOT_OBJECT"); continue
        if set(msg)-MSG_FIELDS: add("UNKNOWN_FIELD")
        mid=msg.get("id")
        if not explicit(mid): add("MESSAGE_WITHOUT_ID")
        elif mid in seen_msg: add("DUPLICATE_MESSAGE_ID")
        else: seen_msg.add(mid)
        if not explicit(msg.get("author")): add("ATTACHMENT_AUTHOR_NOT_EXPLICIT")
        if not explicit(msg.get("conversation_id")): add("ATTACHMENT_CONVERSATION_NOT_EXPLICIT")
        limits=msg.get("limits")
        max_n=max_file=max_total=None; allowed=[]
        if limits is None: add("ATTACHMENT_LIMITS_NOT_DECLARED"); limits={}
        elif not isinstance(limits,dict): add("ATTACHMENT_LIMITS_INVALID"); limits={}
        if isinstance(limits,dict) and set(limits)-LIMIT_FIELDS: add("UNKNOWN_FIELD")
        for field,code in (("max_attachments","MAX_ATTACHMENTS"),("max_file_bytes","MAX_FILE_BYTES"),("max_total_bytes","MAX_TOTAL_BYTES")):
            v=limits.get(field) if isinstance(limits,dict) else None
            if v is None: add(code+"_NOT_DECLARED")
            elif not is_count(v) or v<0: add(code+"_INVALID")
            elif field=="max_attachments": max_n=v
            elif field=="max_file_bytes": max_file=v
            else: max_total=v
        if max_file is not None and max_total is not None and max_total<max_file and (max_n or 0)>0:
            add("ATTACHMENT_LIMITS_INCONSISTENT")
        raw_allowed=limits.get("allowed_types") if isinstance(limits,dict) else None
        if raw_allowed is None: add("ALLOWED_TYPES_NOT_DECLARED")
        elif not isinstance(raw_allowed,list) or not raw_allowed: add("ALLOWED_TYPES_EMPTY")
        else:
            for t in raw_allowed:
                if not isinstance(t,str) or t!=t.strip().lower() or not TYPE_RE.match(t) or "*" in t:
                    add("ALLOWED_TYPE_INVALID")
                else: allowed.append(t)
            if len(allowed)!=len(set(allowed)): add("DUPLICATE_ALLOWED_TYPE")
        atts=msg.get("attachments")
        if atts is None: add("ATTACHMENTS_NOT_DECLARED"); atts=[]
        elif not isinstance(atts,list): add("ATTACHMENTS_NOT_LIST"); atts=[]
        if max_n is not None and len(atts)>max_n: add("ATTACHMENT_COUNT_EXCEEDED")
        seen_att=set(); seen_name=set(); total=0; sizes_ok=True
        for att in atts:
            if not isinstance(att,dict): add("ATTACHMENT_NOT_OBJECT"); sizes_ok=False; continue
            if set(att)-ATT_FIELDS: add("UNKNOWN_FIELD")
            aid=att.get("id")
            if not explicit(aid): add("ATTACHMENT_WITHOUT_ID")
            elif aid in seen_att: add("DUPLICATE_ATTACHMENT_ID")
            else: seen_att.add(aid)
            name=att.get("name")
            if not isinstance(name,str) or not name.strip() or name!=name.strip():
                add("ATTACHMENT_NAME_NOT_EXPLICIT"); name=""
            else:
                low=name.lower()
                if "/" in name or "\\" in name or ".." in name or name.startswith(".") or any(ord(c)<32 for c in name):
                    add("ATTACHMENT_NAME_UNSAFE")
                if low in seen_name: add("DUPLICATE_ATTACHMENT_NAME")
                seen_name.add(low)
                stem,dot,ext=name.rpartition(".")
                if not dot or not stem or not ext: add("ATTACHMENT_NAME_WITHOUT_EXTENSION")
                elif "."+ext.lower() in EXEC_EXT: add("ATTACHMENT_TYPE_EXECUTABLE")
                elif "." in stem and stem.rpartition(".")[2].lower() and ("."+stem.rpartition(".")[2].lower()) in EXEC_EXT:
                    add("ATTACHMENT_NAME_DOUBLE_EXTENSION")
            ctype=att.get("content_type")
            if not isinstance(ctype,str) or not ctype.strip():
                add("ATTACHMENT_TYPE_NOT_DECLARED"); ctype=""
            elif ctype!=ctype.strip().lower() or not TYPE_RE.match(ctype) or "*" in ctype:
                add("ATTACHMENT_TYPE_INVALID"); ctype=ctype.strip().lower()
            elif allowed and ctype not in allowed:
                add("ATTACHMENT_TYPE_NOT_ALLOWED")
            if ctype in EXT_FOR and isinstance(name,str) and "." in name:
                ext="."+name.rpartition(".")[2].lower()
                if ext not in EXT_FOR[ctype]: add("ATTACHMENT_TYPE_EXTENSION_MISMATCH")
            size=att.get("size_bytes")
            if size is None: add("ATTACHMENT_SIZE_NOT_DECLARED"); sizes_ok=False
            elif not is_count(size) or size<=0: add("ATTACHMENT_SIZE_INVALID"); sizes_ok=False
            else:
                total+=size
                if max_file is not None and size>max_file: add("ATTACHMENT_FILE_TOO_LARGE")
            sha=att.get("sha256")
            if sha is not None and not (isinstance(sha,str) and re.fullmatch(r"[0-9a-f]{64}",sha)):
                add("ATTACHMENT_SHA256_INVALID")
        if sizes_ok and max_total is not None and total>max_total: add("ATTACHMENT_TOTAL_TOO_LARGE")
        declared_n=msg.get("declared_attachment_count")
        if declared_n is not None and (not is_count(declared_n) or declared_n!=len(atts)):
            add("ATTACHMENT_COUNT_MISMATCH")
        declared_total=msg.get("declared_total_bytes")
        if declared_total is not None and (not is_count(declared_total) or (sizes_ok and declared_total!=total)):
            add("ATTACHMENT_TOTAL_MISMATCH")
        ts=msg.get("timestamp")
        if ts is None: add("MISSING_TIMESTAMP")
        else:
            try:
                dt=datetime.fromisoformat(str(ts).replace("Z","+00:00"))
                if dt.tzinfo is None: raise ValueError
                if dt>now: add("TIMESTAMP_IN_FUTURE")
            except Exception: add("INVALID_TIMESTAMP")
    return codes

def no_dupes(pairs):
    obj={}
    for k,v in pairs:
        if k in obj: raise ValueError("duplicate key")
        obj[k]=v
    return obj

def reject_constant(name):
    raise ValueError("non-JSON constant: "+name)

def main(argv):
    if len(argv)!=2:
        print(json.dumps({"ok":False,"codes":["INPUT_UNREADABLE"]})); return 2
    try:
        text=open(argv[1],encoding="utf-8").read()
        data=json.loads(text,object_pairs_hook=no_dupes,parse_constant=reject_constant)
    except Exception:
        print(json.dumps({"ok":False,"codes":["INPUT_UNREADABLE"]})); return 2
    codes=check(data)
    print(json.dumps({"ok":not codes,"codes":codes}))
    return 0 if not codes else 1

if __name__=="__main__":
    sys.exit(main(sys.argv))
