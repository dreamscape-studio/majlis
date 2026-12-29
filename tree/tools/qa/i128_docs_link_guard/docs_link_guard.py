#!/usr/bin/env python3
"""Static internal documentation link/file guard (standard library only).

Scans Markdown/MDX/reStructuredText/HTML docs under a root, extracts internal
link targets, and reports missing files, missing heading anchors, targets
escaping the root, empty targets and undefined/duplicate reference labels.
External URLs are never fetched. Fenced code (tracking the opening fence
character and length), indented code blocks and inline code are ignored, and
blanking preserves every character offset so line numbers stay exact.
Every reference definition's target is checked at its definition line,
whether or not the label is ever used (including shortcut uses).
"""
from __future__ import annotations
import argparse, json, re, sys, unicodedata
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.parse import unquote, urlsplit

DOC_EXTS={".md",".markdown",".mdx",".rst",".html",".htm"}
SCHEME=re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
INLINE=re.compile(r"!?\[[^\]]*\]\(\s*(<[^>]*>|[^)\s]+)?(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^)]*\)))?\s*\)")
REFDEF=re.compile(r"^[ \t]{0,3}\[([^\]]+)\]:[ \t]*(<[^>]*>|\S+)?",re.M)
REFUSE=re.compile(r"!\[([^\]]*)\]\[([^\]]*)\]|\[([^\]]+)\]\[([^\]]*)\]")
# href/src must not be the tail of data-href etc.: the preceding char may
# not be '-' or a word character.
HTML=re.compile(r"(?<![-\w])(?:href|src)\s*=\s*(?:\"([^\"]*)\"|'([^']*)')",re.I)
HEADING=re.compile(r"^[ \t]{0,3}#{1,6}[ \t]+(.+?)[ \t]*#*[ \t]*$")
EXPLICIT_ID=re.compile(r"(?:\{#([A-Za-z0-9_:\-.]+)\}|(?<![-\w])id\s*=\s*[\"']([^\"']+)[\"']|(?<![-\w])name\s*=\s*[\"']([^\"']+)[\"'])",re.I)

@dataclass(frozen=True)
class Finding:
    code:str; path:str; line:int; target:str; detail:str

def slug(text:str)->str:
    """GitHub heading slug: lowercase, drop punctuation/symbols/emoji, turn
    each space into one hyphen. Hyphens are NOT collapsed and the result is
    NOT stripped, so "A  B" -> "a--b" and an emoji-led heading keeps its
    leading hyphen ("🚀 Start" -> "-start"), matching GitHub."""
    text=re.sub(r"!?\[([^\]]*)\]\([^)]*\)",r"\1",text)
    text=re.sub(r"!?\[([^\]]*)\]\[[^\]]*\]",r"\1",text)
    text=re.sub(r"<[^>]+>","",text)
    text=re.sub(r"(?<!\w)__([^_]+)__(?!\w)",r"\1",text)
    text=re.sub(r"(?<!\w)_([^_]+)_(?!\w)",r"\1",text)
    text=text.replace("`","").strip().lower()
    out=[]
    for ch in text:
        if ch.isspace(): out.append("-")
        elif ch in "-_" or unicodedata.category(ch)[0] in "LNM": out.append(ch)
    return "".join(out)

def _blank(s:str)->str:
    """Replace every char except newline with a space (offsets preserved)."""
    return "".join("\n" if c=="\n" else " " for c in s)

def _strip_inline(text:str,unwrap:bool)->str:
    """Blank inline code spans (same-length backtick runs), preserving
    length. With unwrap=True only the backtick runs are blanked and the
    code text is kept (heading slugs include inline-code text)."""
    out=list(text); i=0; n=len(text)
    while i<n:
        if text[i]!="`":
            i+=1; continue
        j=i
        while j<n and text[j]=="`": j+=1
        run=j-i; k=j; close=None
        while k<n:
            if text[k]=="`":
                m=k
                while m<n and text[m]=="`": m+=1
                if m-k==run: close=(k,m); break
                k=m
            else: k+=1
        if close is None:
            i=j; continue
        if unwrap:
            # Delete the ticks (offsets do not matter for anchor slugs);
            # blanking them would invent double spaces -> double hyphens.
            for p in range(i,j): out[p]=""
            for p in range(close[0],close[1]): out[p]=""
        else:
            for p in range(i,close[1]):
                if out[p]!="\n": out[p]=" "
        i=close[1]
    return "".join(out)

def strip_code(text:str,unwrap_inline:bool=False)->str:
    """Blank fenced code (opening char+length tracked; a closing fence must
    use the same char, be at least as long, and carry no info string),
    indented code blocks (4 spaces/tab where a block can start, i.e. not
    interrupting a paragraph) and inline code. Length is preserved."""
    lines=text.splitlines(True); out=[]; fence=None; prev_block=True
    for line in lines:
        bare=line.rstrip("\r\n")
        if fence is not None:
            m=re.match(r"^[ ]{0,3}(`{3,}|~{3,})[ \t]*$",bare)
            out.append(_blank(line))
            if m and m.group(1)[0]==fence[0] and len(m.group(1))>=fence[1]:
                fence=None; prev_block=True
            continue
        m=re.match(r"^[ ]{0,3}(`{3,}|~{3,})(.*)$",bare)
        if m and not (m.group(1)[0]=="`" and "`" in m.group(2)):
            fence=(m.group(1)[0],len(m.group(1)))
            out.append(_blank(line)); prev_block=True; continue
        if prev_block and re.match(r"^(?: {4}|\t)",line):
            out.append(_blank(line)); prev_block=True; continue
        out.append(line)
        prev_block=(bare.strip()=="" or bool(HEADING.match(bare))
                    or bool(re.match(r"^[ ]{0,3}(?:-{3,}|={3,}|\*{3,}|_{3,})[ \t]*$",bare)))
    return _strip_inline("".join(out),unwrap_inline)

def anchors(text:str)->set[str]:
    """Heading slugs (ATX and setext, in document order so duplicate
    suffixes match) plus explicit ids. Code is stripped first, so headings
    and ids inside fenced/indented/inline code never count; inline-code
    text inside a real heading still contributes to its slug."""
    found=set(); counts={}
    lines=strip_code(text,unwrap_inline=True).splitlines()
    heads=[]; i=0
    while i<len(lines):
        m=HEADING.match(lines[i])
        if m:
            heads.append(m.group(1)); i+=1; continue
        if (lines[i].strip() and i+1<len(lines)
                and re.match(r"^[ ]{0,3}(?:=+|-+)[ \t]*$",lines[i+1])
                and not re.match(r"^[ ]{0,3}(?:[-*+]|\d+[.)])[ \t]",lines[i])
                and not lines[i].lstrip().startswith(("#",">","|"))):
            heads.append(lines[i].strip()); i+=2; continue
        i+=1
    for h in heads:
        s=slug(h)
        if not s: continue
        n=counts.get(s,0); counts[s]=n+1
        found.add(s if n==0 else f"{s}-{n}")
    for m in EXPLICIT_ID.finditer(strip_code(text)):
        for g in m.groups():
            if g: found.add(g)
    return found

def line_no(text:str,pos:int)->int: return text.count("\n",0,pos)+1
def norm_label(s:str)->str: return " ".join(s.strip().lower().split())
def clean_target(raw:str|None)->str:
    if raw is None: return ""
    raw=raw.strip()
    return raw[1:-1].strip() if raw.startswith("<") and raw.endswith(">") else raw

def extract(text:str):
    """Yield (kind, target_or_label, pos, def_target). Footnote definitions
    ([^x]: ...) are not link references and are skipped."""
    clean=strip_code(text)
    for m in REFDEF.finditer(clean):
        if m.group(1).strip().startswith("^"): continue
        yield ("def",norm_label(m.group(1)),m.start(),clean_target(m.group(2)))
    body=REFDEF.sub(lambda m:" "*len(m.group(0)),clean)
    for m in INLINE.finditer(body): yield ("link",clean_target(m.group(1)),m.start(),None)
    for m in REFUSE.finditer(body):
        text_part=m.group(1) if m.group(1) is not None else m.group(3)
        label=m.group(2) if m.group(2) is not None else m.group(4)
        if (label or text_part).strip().startswith("^"): continue
        yield ("ref",norm_label(label or text_part),m.start(),None)
    for m in HTML.finditer(body): yield ("link",m.group(1) or m.group(2) or "",m.start(),None)

def scan(root:Path)->list[Finding]:
    root=root.resolve(); findings=[]; anchor_cache={}
    if not root.is_dir(): raise ValueError(f"root is not a directory: {root}")
    docs=sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in DOC_EXTS
                and not any(part in {".git","node_modules","__pycache__"} for part in p.parts))
    for doc in docs:
        rel=doc.relative_to(root).as_posix()
        try: text=doc.read_text(encoding="utf-8")
        except (OSError,UnicodeDecodeError) as e:
            findings.append(Finding("UNREADABLE",rel,1,"",str(e))); continue
        items=list(extract(text)); defs={}
        for kind,val,pos,target in items:
            if kind!="def": continue
            if val in defs:
                findings.append(Finding("DUPLICATE_REFERENCE",rel,line_no(text,pos),val,"reference label defined more than once"))
            else: defs[val]=(target,pos)
        # Every definition target is checked once, at its definition line,
        # used or not; explicit/collapsed/shortcut uses are covered by that.
        targets=[(target,pos) for target,pos in defs.values()]
        targets+=[(val,pos) for kind,val,pos,_ in items if kind=="link"]
        for kind,val,pos,_ in items:
            if kind=="ref" and val not in defs:
                findings.append(Finding("UNDEFINED_REFERENCE",rel,line_no(text,pos),val,"reference label has no definition"))
        for raw,pos in targets:
            line=line_no(text,pos)
            if raw=="":
                findings.append(Finding("EMPTY_TARGET",rel,line,raw,"link target is empty")); continue
            if SCHEME.match(raw) or raw.startswith("//"): continue
            split=urlsplit(raw); path_part=unquote(split.path); frag=unquote(split.fragment)
            if path_part.startswith("/"):
                candidate=(root/path_part.lstrip("/")).resolve()
            elif path_part:
                candidate=(doc.parent/path_part).resolve()
            else:
                candidate=doc.resolve()
            try: candidate.relative_to(root)
            except ValueError:
                findings.append(Finding("ESCAPES_ROOT",rel,line,raw,"target resolves outside the scan root")); continue
            if candidate.is_dir():
                idx=[candidate/n for n in ("README.md","index.md","index.html","README.rst")]
                hit=next((p for p in idx if p.is_file()),None)
                if hit is None:
                    findings.append(Finding("MISSING_FILE",rel,line,raw,"directory has no README/index document")); continue
                candidate=hit.resolve()
            if not candidate.is_file():
                parent=candidate.parent; hint=""
                if parent.is_dir():
                    near=[p.name for p in parent.iterdir() if p.name.lower()==candidate.name.lower()]
                    if near: hint=f" (case differs from {near[0]})"
                findings.append(Finding("MISSING_FILE",rel,line,raw,f"target file does not exist{hint}")); continue
            if frag and candidate.suffix.lower() in DOC_EXTS:
                if candidate not in anchor_cache:
                    try: anchor_cache[candidate]=anchors(candidate.read_text(encoding="utf-8"))
                    except (OSError,UnicodeDecodeError): anchor_cache[candidate]=set()
                if frag not in anchor_cache[candidate]:
                    findings.append(Finding("MISSING_ANCHOR",rel,line,raw,"no heading or explicit id matches the fragment"))
    return sorted(findings,key=lambda f:(f.path,f.line,f.code,f.target))

def main(argv=None)->int:
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root",nargs="?",default=".")
    ap.add_argument("--format",choices=("text","json"),default="text")
    a=ap.parse_args(argv)
    try: findings=scan(Path(a.root))
    except ValueError as e:
        print(f"error: {e}",file=sys.stderr); return 2
    if a.format=="json":
        # Echo the root exactly as given; never leak a resolved local path.
        print(json.dumps({"root":a.root,"findings":[asdict(f) for f in findings],
                          "errors":len(findings)},ensure_ascii=False,indent=2))
    else:
        for f in findings: print(f"{f.path}:{f.line}: {f.code} {f.target!r} — {f.detail}")
        print(f"{len(findings)} error(s)")
    return 1 if findings else 0
if __name__=="__main__": raise SystemExit(main())
