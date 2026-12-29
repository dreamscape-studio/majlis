#!/usr/bin/env python3
"""Read-only guard for Knowledge-upload claims in delivery reports (I-498).

Each upload claim phrase (Arabic or English) must carry a checkable
filename plus a size or SHA-256 inside its own phrase, or on the
immediately following labelled line. Exit 0 clean, 1 violations (JSON
codes only), 2 unreadable input (absent/empty/bad UTF-8/no argument),
never a traceback.
"""
import json, re, sys

ARABIC_DIGITS=str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹","01234567890123456789")
CLAIM=re.compile(r"(knowledge|المعرفة)",re.I)
UPLOAD=re.compile(r"(upload|uploaded|added|رفع|رفعت|مرفوع|أضيف|اضيف|أضفت|في\s+knowledge|إلى\s+knowledge|الى\s+knowledge|in\s+knowledge|to\s+knowledge)",re.I)
VERB=re.compile(r"(upload|uploaded|added|رفع|رفعت|مرفوع|أضيف|اضيف|أضفت)",re.I)
# R1: negation only when it governs the upload phrase itself; markers
# elsewhere (NOT TESTED/BLOCKED/claiming/verifying) never mask a claim.
# R2: a negated upload phrase exempts only its own clause. A negation
# about another item (pending upload of the report, no upload evidence,
# the report was not uploaded, التقرير لم يُرفع) beside an unsupported
# claim no longer masks that claim, and evidence in one clause does not
# cover a claim in another clause on the same line.
NEGATED=re.compile(r"(بلا\s+رفع|لم\s+يُ?رفع|لا\s+رفع|not\s+(?:yet\s+)?uploaded|no\s+upload|بانتظار\s+الرفع|pending\s+upload|upload\s+pending)",re.I)
FILENAME=re.compile(r"[\w\-./]+\.(?:zip|md|py|json|sha256|txt|dart|ya?ml|toml|png|jpe?g|pdf)\b",re.I)
SIZE=re.compile(r"\d[\d,]*\s*(?:بايت|bytes?|B|KB|MB|GB|KiB|MiB)\b")
SHA=re.compile(r"(?:sha-?256\s*[:=]?\s*)?[0-9a-f]{64}\b|sha-?256\s*[:=]?\s*[0-9a-f]{8,63}(?:…|\.\.\.)[0-9a-f]{0,16}",re.I)
LABEL=re.compile(r"^\s*[-*]?\s*(file|files|filename|evidence|size|sha-?256|الملف|الملفات|الدليل|الحجم|البصمة)\s*[:：]",re.I)
# Clause boundaries: sentence/clause punctuation. A comma counts only
# before a space (not in 1,234) and a full stop only before space/end
# (not in report.md or 1.5).
BOUNDARY=re.compile(r"[;؛]|\.(?=\s|$)|[,،](?=\s)")

def norm(s): return s.translate(ARABIC_DIGITS)
def claim_text(line):
    # Titles, code spans and identifiers/paths naming this guard are not claims.
    if line.lstrip().startswith("#"): return ""
    t=re.sub(r"`[^`]*`"," ",line)
    return re.sub(r"\S*_\S*"," ",t)
def evidence(text):
    t=norm(text)
    return bool(FILENAME.search(t)), bool(SIZE.search(t) or SHA.search(t))
def split_clause(clause):
    """Split one clause at negated upload phrases and at a further
    upload verb after a completed (Knowledge-naming) or negated phrase,
    so each resulting piece holds at most one claim phrase."""
    cuts=set()
    for m in NEGATED.finditer(clause):
        if m.start()>0: cuts.add(m.start())
    verbs=list(VERB.finditer(clause))
    for prev,cur in zip(verbs,verbs[1:]):
        between=clause[prev.end():cur.start()]
        if CLAIM.search(between) or NEGATED.search(clause[:cur.start()]):
            # Keep a subject/filename directly before the verb with it
            # only when a boundary already separated the phrases; here
            # fail closed and cut at the verb itself.
            if not any(prev.end()<=c<=cur.start() for c in cuts):
                cuts.add(cur.start())
    pieces=[]; start=0
    for c in sorted(cuts):
        if clause[start:c].strip(): pieces.append(clause[start:c])
        start=c
    if clause[start:].strip(): pieces.append(clause[start:])
    return pieces
def units(line):
    """Claim phrases on a line: clauses split on punctuation, then on
    negated phrases; a clause with no upload marker (e.g. a sha256
    continuation) merges into the previous phrase, and a leading such
    clause attaches to the first phrase."""
    if line.lstrip().startswith("#"): return []
    pieces=[]
    for clause in BOUNDARY.split(line):
        pieces.extend(split_clause(clause))
    out=[]; prefix=""
    for piece in pieces:
        if UPLOAD.search(claim_text(piece)):
            out.append(prefix+piece); prefix=""
        elif out:
            out[-1]+=piece
        else:
            prefix+=piece
    if prefix and out: out[-1]+=prefix
    elif prefix: out.append(prefix)
    return out
def check(text):
    lines=text.splitlines(); codes=set(); claims=0
    for i,line in enumerate(lines):
        labelled=""
        for nxt in lines[i+1:i+3]:
            if not nxt.strip(): continue
            if LABEL.search(nxt): labelled=nxt
            break
        phrases=[u for u in units(line)
                 if CLAIM.search(claim_text(u)) and UPLOAD.search(claim_text(u))]
        for j,unit in enumerate(phrases):
            if NEGATED.search(claim_text(unit)): continue
            claims+=1
            # The following labelled line covers only the last phrase.
            scope=unit+("\n"+labelled if labelled and j==len(phrases)-1 else "")
            has_name,has_proof=evidence(scope)
            if not has_name: codes.add("MISSING_FILENAME")
            if not has_proof: codes.add("MISSING_SIZE_OR_SHA256")
    if claims==0: codes.add("NO_KNOWLEDGE_UPLOAD_CLAIM")
    return sorted(codes)
def main(argv):
    if len(argv)!=2:
        print(json.dumps({"codes":["UNREADABLE_INPUT"]})); return 2
    try:
        raw=open(argv[1],"rb").read()
        if not raw.strip(): raise ValueError("empty")
        text=raw.decode("utf-8")
    except Exception:
        print(json.dumps({"codes":["UNREADABLE_INPUT"]})); return 2
    codes=check(text)
    print(json.dumps({"codes":codes}))
    return 1 if codes else 0
if __name__=="__main__":
    sys.exit(main(sys.argv))
