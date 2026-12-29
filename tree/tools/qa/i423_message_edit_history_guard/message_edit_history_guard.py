"""I-423 guard: message edit history. Read-only, stdlib only.

Every edit record must carry the previous version, an actor, and a
non-regressing timestamp; any missing piece fails closed. No literal
secret in the log. Output is codes only; values are never echoed.
Exit 0 clean, 1 findings, 2 unreadable/empty/non-UTF-8/invalid JSON.
Input: JSON object {"edits":[{...}, ...]} or a JSON list of edits.
Each edit: message_id, previous_version (or previous), actor (or
edited_by), edited_at (ISO-8601 or epoch seconds).
"""
import argparse, json, re, sys
from datetime import datetime, timezone
from pathlib import Path

SECRET=re.compile(r"(?i)\b(token|secret|password|api[_-]?key|private[_-]?key)\"?\s*[:=]\s*\"?([^\s\",}]+)")
SAFE=re.compile(r"^(\$\{.*\}|<.*>|REDACTED|CHANGE_ME|placeholder|\*+)$",re.I)

def parse_ts(v):
    if isinstance(v,(int,float)) and not isinstance(v,bool):
        return float(v)
    if isinstance(v,str) and v.strip():
        s=v.strip().replace("Z","+00:00")
        try:
            d=datetime.fromisoformat(s)
        except ValueError:
            return None
        if d.tzinfo is None: d=d.replace(tzinfo=timezone.utc)
        return d.timestamp()
    return None

def check(data):
    codes=[]
    text=json.dumps(data,ensure_ascii=False)
    for m in SECRET.finditer(text):
        if not SAFE.match(m.group(2)):
            codes.append("SECRET_LITERAL_IN_EDIT_LOG"); break
    edits=data.get("edits") if isinstance(data,dict) else data
    if not isinstance(edits,list) or not edits:
        return codes+["EDIT_LOG_EMPTY"]
    last={}
    for e in edits:
        if not isinstance(e,dict):
            codes.append("EDIT_RECORD_INVALID"); continue
        prev=e.get("previous_version",e.get("previous"))
        if prev is None or (isinstance(prev,str) and not prev.strip()):
            codes.append("EDIT_WITHOUT_PREVIOUS_VERSION")
        actor=e.get("actor",e.get("edited_by"))
        if not actor or (isinstance(actor,str) and not actor.strip()):
            codes.append("EDIT_WITHOUT_ACTOR")
        ts=parse_ts(e.get("edited_at",e.get("timestamp")))
        if ts is None:
            codes.append("EDIT_WITHOUT_TIMESTAMP")
        else:
            mid=e.get("message_id","")
            if mid in last and ts<last[mid]:
                codes.append("EDIT_TIMESTAMP_REGRESSED")
            else:
                last[mid]=max(ts,last.get(mid,ts))
    # de-duplicate preserving order
    seen=set(); out=[]
    for c in codes:
        if c not in seen: seen.add(c); out.append(c)
    return out

def main(argv=None):
    ap=argparse.ArgumentParser(); ap.add_argument("path"); a=ap.parse_args(argv)
    try:
        raw=Path(a.path).read_bytes()
        if not raw.strip(): raise ValueError
        data=json.loads(raw.decode("utf-8"))
    except Exception:
        print(json.dumps({"violations":["INPUT_UNREADABLE"]})); return 2
    codes=check(data)
    print(json.dumps({"violations":codes}))
    return 1 if codes else 0

if __name__=="__main__":
    sys.exit(main())
