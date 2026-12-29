#!/usr/bin/env python3
"""I-475 QA guard: bidi / ZWNJ-ZWJ control characters in UI texts and .arb files.

Exit 0 clean, 1 findings, 2 absent/unparseable input (fail closed).
Findings print file, line, code and codepoint only -- never the text itself.
"""
import json, sys
from pathlib import Path

EXTS={".arb",".json",".txt",".md",".html",".dart"}
OVERRIDE={0x202A,0x202B,0x202C,0x202D,0x202E}
ISOLATE_OPEN={0x2066,0x2067,0x2068}
ISOLATE_CLOSE=0x2069
ZWNJ,ZWJ=0x200C,0x200D
JOINERS={ZWNJ,ZWJ}
LRM,RLM,ALM=0x200E,0x200F,0x061C
MARKS={LRM,RLM,ALM}

def check_text(text, where, out):
    # bidi overrides/embeddings: never allowed in UI strings
    for i,ch in enumerate(text):
        cp=ord(ch)
        if cp in OVERRIDE:
            out.append((where,"BIDI_OVERRIDE",cp))
        elif cp in MARKS and (i==0 or i==len(text)-1):
            out.append((where,"DIRECTION_MARK_AT_EDGE",cp))
        elif cp<0x20 and ch not in "\n\t\r":
            out.append((where,"C0_CONTROL",cp))
        elif 0x7F<=cp<=0x9F:
            out.append((where,"C1_CONTROL",cp))
    # isolates must balance in order: depth never negative, ends at zero
    depth=0; isolate_bad=False
    for ch in text:
        cp=ord(ch)
        if cp in ISOLATE_OPEN:
            depth+=1
        elif cp==ISOLATE_CLOSE:
            depth-=1
            if depth<0:
                isolate_bad=True; depth=0
    if isolate_bad or depth!=0:
        out.append((where,"BIDI_ISOLATE_UNBALANCED",ISOLATE_CLOSE))
    # ZWNJ/ZWJ: only between two non-space, non-joiner characters
    for i,ch in enumerate(text):
        if ord(ch) in JOINERS:
            prev=text[i-1] if i>0 else ""
            nxt=text[i+1] if i+1<len(text) else ""
            if not prev or not nxt:
                out.append((where,"JOINER_AT_EDGE",ord(ch)))
            elif prev.isspace() or nxt.isspace():
                out.append((where,"JOINER_ADJACENT_SPACE",ord(ch)))
            elif ord(prev) in JOINERS or ord(nxt) in JOINERS:
                out.append((where,"JOINER_DOUBLED",ord(ch)))

def walk_json(node, where, out):
    if isinstance(node,str):
        check_text(node,where,out)
    elif isinstance(node,dict):
        for k,v in node.items():
            check_text(k,where,out); walk_json(v,where,out)
    elif isinstance(node,list):
        for v in node: walk_json(v,where,out)

def no_dupes(pairs):
    seen=set()
    for k,_ in pairs:
        if k in seen: raise ValueError("duplicate key: "+k)
        seen.add(k)
    return dict(pairs)

def scan(root):
    root=Path(root)
    if not root.exists():
        print(f"ABSENT {root}"); return 2
    files=[root] if root.is_file() else sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in EXTS)
    if not files:
        print(f"NO_FILES {root}"); return 2
    findings=[]
    for p in files:
        try:
            text=p.read_text(encoding="utf-8")
        except (OSError,UnicodeDecodeError) as e:
            print(f"UNREADABLE {p}: {type(e).__name__}"); return 2
        if p.suffix.lower() in (".arb",".json"):
            try:
                data=json.loads(text,object_pairs_hook=no_dupes)
            except ValueError as e:
                print(f"PARSE_ERROR {p}: {e}"); return 2
            local=[]; walk_json(data,str(p),local); findings+=local
        else:
            # split on \n only: splitlines() would swallow VT/FF/NEL controls
            for n,line in enumerate(text.split("\n"),1):
                local=[]; check_text(line,f"{p}:{n}",local); findings+=local
    for where,code,cp in findings:
        print(f"{where} {code} U+{cp:04X}")
    print(f"files={len(files)} findings={len(findings)}")
    return 1 if findings else 0

if __name__=="__main__":
    if len(sys.argv)!=2:
        print("usage: bidi_control_guard.py <root>"); sys.exit(2)
    sys.exit(scan(sys.argv[1]))
