#!/usr/bin/env python3
"""I-332 contrast + hard-coded color guard. Exit 0 pass, 1 violation, 2 usage.

R1 fix: catches #RGB/#RGBA/#RRGGBB/#RRGGBBAA, rgb()/rgba()/hsl()/hsla(),
Color(0x..), Color.fromRGBO/fromARGB, and bare 0xAARRGGBB literals.
R2 fix: exemption is by resolved path inside this palette directory only
(never by file name), and .scss/.sass/.less/.ts/.tsx/.js/.jsx/.vue are scanned.
"""
import json,re,sys,pathlib
def lum(hexv):
    c=[int(hexv[i:i+2],16)/255 for i in (1,3,5)]
    c=[x/12.92 if x<=0.03928 else ((x+0.055)/1.055)**2.4 for x in c]
    return 0.2126*c[0]+0.7152*c[1]+0.0722*c[2]
def ratio(a,b):
    la,lb=lum(a),lum(b); hi,lo=max(la,lb),min(la,lb)
    return (hi+0.05)/(lo+0.05)
PAT=re.compile(
    r"#[0-9A-Fa-f]{8}\b|#[0-9A-Fa-f]{6}\b|#[0-9A-Fa-f]{4}\b|#[0-9A-Fa-f]{3}\b"
    r"|\b(?:rgb|rgba|hsl|hsla)\s*\("
    r"|\bColor\s*\.\s*from(?:RGBO|ARGB)\s*\("
    r"|\bColor\s*\(\s*0x[0-9A-Fa-f]+\s*\)"
    r"|\b0x[0-9A-Fa-f]{8}\b")
EXTS={".dart",".css",".scss",".sass",".less",".ts",".tsx",".js",".jsx",".html",".vue"}
def main(argv):
    here=pathlib.Path(__file__).resolve().parent
    exempt={(here/n).resolve() for n in ("palette.dart","palette.css","tokens.json")}
    try:
        data=json.loads((here/"tokens.json").read_text())
    except Exception as e:
        print(f"usage error: tokens.json unreadable: {e}"); return 2
    t=data["tokens"]; bad=[]
    for fg,bg,minr in data["approved_text_pairs"]:
        r=ratio(t[fg],t[bg]); print(f"{fg} on {bg}: {r:.2f} (min {minr})")
        if r<minr: bad.append(f"contrast {fg}/{bg} {r:.2f}<{minr}")
    for fg,bg in [("gold-600","navy-950"),("gold-500","white"),("gold-300","white")]:
        print(f"unapproved {fg} on {bg}: {ratio(t[fg],t[bg]):.2f}")
    for target in argv[1:]:
        p=pathlib.Path(target)
        if not p.exists():
            print(f"usage error: no such path: {target}"); return 2
        files=[p] if p.is_file() else sorted(f for f in p.rglob("*") if f.is_file() and f.suffix.lower() in EXTS)
        for f in files:
            if f.resolve() in exempt: continue
            for i,line in enumerate(f.read_text(errors="ignore").splitlines(),1):
                if PAT.search(line): bad.append(f"hard-coded color {f}:{i}: {line.strip()[:80]}")
    if bad:
        print("FAIL"); [print(" -",b) for b in bad]; return 1
    print("PASS"); return 0
if __name__=="__main__": sys.exit(main(sys.argv))
