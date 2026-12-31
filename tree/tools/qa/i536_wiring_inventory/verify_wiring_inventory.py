#!/usr/bin/env python3
"""Verify I-536 wiring inventory: completeness, allowed statuses, sources, NOT TESTED split."""
import json, sys
from pathlib import Path
ALLOWED={"merged","accepted_not_merged","in_progress","unknown"}
EXPECTED=[f"I-{n}" for n in range(228,249)]
def verify(data):
    errors=[]
    rows=data.get("rows",[])
    ids=[r.get("id") for r in rows]
    if ids!=EXPECTED:
        errors.append(f"rows must be exactly I-228..I-248 in order, got {ids}")
    for r in rows:
        if r.get("status") not in ALLOWED:
            errors.append(f"{r.get('id')}: status not allowed: {r.get('status')!r}")
        for field in ("source","next_step","owner"):
            if not str(r.get(field,"")).strip():
                errors.append(f"{r.get('id')}: empty {field}")
        if r.get("status")!="unknown" and "seq" not in str(r.get("source","")):
            errors.append(f"{r.get('id')}: source lacks seq evidence")
    nt=data.get("not_tested",{})
    for b in nt.get("blocked",[]):
        if not str(b.get("reason","")).strip():
            errors.append(f"blocked {b.get('id')}: missing named reason")
        if not str(b.get("owner","")).strip() or not str(b.get("next_step","")).strip():
            errors.append(f"blocked {b.get('id')}: missing owner/next_step")
    for b in nt.get("not_done_yet",[]):
        if not str(b.get("owner","")).strip() or not str(b.get("next_step","")).strip():
            errors.append(f"not_done_yet {b.get('id')}: missing owner/next_step")
    if not nt.get("blocked") or not nt.get("not_done_yet"):
        errors.append("NOT TESTED must split into non-empty blocked and not_done_yet")
    return errors
def main(argv):
    if len(argv)!=2:
        print("usage: verify_wiring_inventory.py <inventory.json>",file=sys.stderr); return 2
    p=Path(argv[1])
    if not p.is_file():
        print(f"missing file: {p}",file=sys.stderr); return 2
    data=json.loads(p.read_text(encoding="utf-8"))
    errors=verify(data)
    if errors:
        for e in errors: print("ERROR:",e)
        return 1
    from collections import Counter
    c=Counter(r["status"] for r in data["rows"])
    print(f"PASS rows={len(data['rows'])} "+ " ".join(f"{k}={c.get(k,0)}" for k in sorted(ALLOWED)))
    return 0
if __name__=="__main__":
    sys.exit(main(sys.argv))
