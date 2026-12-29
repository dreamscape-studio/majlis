#!/usr/bin/env python3
"""Guard consistency of a usage-limit report (I-515).

Checks visible text for a used percentage and a remaining percentage
(Arabic or English, Western or Arabic-Indic digits). The pair must sum
to 100. Used >= 90% raises a warning level; used >= 95% raises a
block-new-tasks level. Consistent reports exit 0 (level in JSON),
inconsistent/incomplete reports exit 1, usage/IO errors exit 2.
Text inside fenced code, blockquotes, inline code and HTML comments
is not counted.
"""
import json, re, sys
from pathlib import Path

DIGITS=str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹","01234567890123456789")
USED=r"(?:used|usage|المستخدم|مستخدم|استهلاك|المستهلك)"
REM=r"(?:remaining|left|المتبقي|متبقٍ|متبقي|الباقي|باقي)"
NUM=r"(-?\d+(?:\.\d+)?)\s*%"

def visible(text):
    text=re.sub(r"```.*?```","",text,flags=re.S)
    text=re.sub(r"<!--.*?-->","",text,flags=re.S)
    text=re.sub(r"`[^`]*`","",text)
    lines=[l for l in text.splitlines() if not l.lstrip().startswith(">")]
    return "\n".join(lines)

def find(text,label):
    vals=set()
    for m in re.finditer(label+r"(?:\s*(?:is|of|:|=|-|–|—)\s*|\s+)"+NUM,text,re.I):
        vals.add(float(m.group(1)))
    # Number-first ("90% remaining"): skip a number already claimed by a
    # preceding label, e.g. "used 90% remaining 10%" must not also read
    # 90 as the remaining value (I-515 R1).
    claimed=re.compile(r"(?:"+USED+r"|"+REM+r")(?:\s*(?:is|of|:|=|-|–|—)\s*|\s+)$",re.I)
    for m in re.finditer(NUM+r"\s*(?:من\s*)?"+label,text,re.I):
        if claimed.search(text[:m.start()]): continue
        vals.add(float(m.group(1)))
    return vals

def check(text):
    t=visible(text).translate(DIGITS).replace("٪","%").replace("٫",".")
    used,rem=find(t,USED),find(t,REM)
    errors=[]
    if len(used)!=1: errors.append(f"used values found: {sorted(used)}")
    if len(rem)!=1: errors.append(f"remaining values found: {sorted(rem)}")
    u=r=None
    if len(used)==1 and len(rem)==1:
        u,r=next(iter(used)),next(iter(rem))
        if not (0<=u<=100 and 0<=r<=100): errors.append(f"out of range: used={u} remaining={r}")
        if abs(u+r-100)>0.01: errors.append(f"used+remaining={u+r} != 100 (used={u}, remaining={r})")
    level="unknown"
    if u is not None:
        level="block_new_tasks" if u>=95 else "warn_90" if u>=90 else "normal"
    return {"ok":not errors,"used":u,"remaining":r,"level":level,
            "warn_90":bool(u is not None and u>=90),
            "block_new_tasks":bool(u is not None and u>=95),"errors":errors}

def main(argv):
    if len(argv)!=2:
        print(json.dumps({"ok":False,"errors":["usage: usage_limit_report_guard.py <file>"]})); return 2
    try: text=Path(argv[1]).read_text(encoding="utf-8")
    except OSError as e:
        print(json.dumps({"ok":False,"errors":[str(e)]})); return 2
    result=check(text); print(json.dumps(result,ensure_ascii=False))
    return 0 if result["ok"] else 1

if __name__=="__main__": raise SystemExit(main(sys.argv))
