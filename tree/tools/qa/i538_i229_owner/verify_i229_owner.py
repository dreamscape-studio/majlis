#!/usr/bin/env python3
import json, sys, pathlib
def check(d):
    errs=[]
    if d.get("task")!="I-229": errs.append("task")
    if d.get("implementer")!="Muse 3": errs.append("implementer!=Muse 3")
    if d.get("reviewer")!="Muse 4": errs.append("reviewer!=Muse 4")
    if d.get("path")!="app/lib/wiring/relay_send_queue/": errs.append("path")
    seqs=[e.get("seq") for e in d.get("evidence",[])]
    for s in (18920,18922,18954,19614):
        if s not in seqs: errs.append(f"missing seq {s}")
    comp=d.get("competing_candidates",[])
    if not any(c.get("name")=="Muse 2" and "I-250" in c.get("disposition","") for c in comp):
        errs.append("Muse 2 renumber disposition missing")
    if "NOT DONE YET" not in d.get("delivery_status",""): errs.append("delivery_status")
    cov=d.get("coverage",{})
    if "4919" not in cov.get("knowledge","") or "297" not in cov.get("knowledge",""): errs.append("knowledge coverage")
    if "18801" not in cov.get("group",""): errs.append("group coverage")
    return errs
def main(argv):
    if len(argv)!=2: print("usage: verify_i229_owner.py <owner.json>"); return 2
    p=pathlib.Path(argv[1])
    if not p.is_file(): print(f"missing: {p}"); return 2
    try: d=json.loads(p.read_text())
    except Exception as e: print(f"FAIL parse: {e}"); return 1
    errs=check(d)
    if errs: print("FAIL "+", ".join(errs)); return 1
    print(f"PASS owner={d['implementer']} reviewer={d['reviewer']} evidence={len(d['evidence'])}")
    return 0
if __name__=="__main__": sys.exit(main(sys.argv))
