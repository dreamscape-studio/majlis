"""Locale fallback chain guard. Stdlib only, static, no network/execution.

Input JSON: {"default":"en","locales":{"ar_EG":{"fallback":"ar","keys":[...]},
"ar":{"fallback":"en","keys":[...]},"en":{"fallback":null,"keys":[...]}}}
Checks: default exists, every chain ends at default, no cycles, no unknown
fallback, no self-fallback, keys resolvable through the chain (a locale may
omit a default key only if an ancestor provides it), no duplicate keys,
no duplicate JSON object keys at any level, locale tag shape and canonical
uniqueness, required fallback/keys fields in every entry.
Tags: language 2-3 letters, optional region 2 letters, separator "_" or "-".
Canonical form lowercases language, uppercases region, separator "_":
ar_eg, ar_EG and ar-eg are the same locale (DUPLICATE_LOCALE if repeated).
UNRESOLVABLE_KEY is a companion diagnostic of a broken chain: a chain that
reaches the default always resolves every default key by definition.
"""
from __future__ import annotations
import argparse, json, re, sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class Issue:
    code: str; locale: str; detail: str
    def __str__(self): return f"{self.code} {self.locale}: {self.detail}"

_TAG=re.compile(r"^([A-Za-z]{2,3})(?:[_-]([A-Za-z]{2}))?$")

def _canonical(tag):
    m=_TAG.match(tag) if isinstance(tag,str) else None
    if not m: return None
    return m.group(1).lower()+("_"+m.group(2).upper() if m.group(2) else "")

def check(data):
    issues=[]
    if not isinstance(data,dict):
        return [Issue("INVALID_STRUCTURE","*","top level must be an object")]
    default=data.get("default"); locales=data.get("locales")
    if not isinstance(locales,dict) or not locales:
        return [Issue("INVALID_STRUCTURE","*","locales must be a non-empty object")]
    canon={}
    for tag in locales:
        c=_canonical(tag)
        if c is None:
            issues.append(Issue("INVALID_TAG",tag,"expected ll/lll or ll_RR (2-3 letter language, 2 letter region)"))
        elif c in canon:
            issues.append(Issue("DUPLICATE_LOCALE",tag,f"same locale as {canon[c]!r} after canonicalization ({c})"))
        else:
            canon[c]=tag
    def resolve(ref):
        c=_canonical(ref)
        return canon.get(c) if c else None
    default_tag=resolve(default) if isinstance(default,str) else None
    if default_tag is None:
        issues.append(Issue("MISSING_DEFAULT",str(default),"default locale not in locales"))
    norm={}
    for tag,entry in locales.items():
        if not isinstance(entry,dict):
            issues.append(Issue("INVALID_STRUCTURE",tag,"entry must be an object")); entry={}
        for field in ("fallback","keys"):
            if field not in entry:
                issues.append(Issue("INVALID_STRUCTURE",tag,f"missing required field {field!r}"))
        fb=entry.get("fallback"); keys=entry.get("keys",[])
        if fb is not None and not isinstance(fb,str):
            issues.append(Issue("INVALID_STRUCTURE",tag,"fallback must be string or null")); fb=None
        if not isinstance(keys,list) or not all(isinstance(k,str) for k in keys):
            issues.append(Issue("INVALID_STRUCTURE",tag,"keys must be a list of strings")); keys=[]
        dup=sorted(k for k,n in Counter(keys).items() if n>1)
        if dup:
            issues.append(Issue("DUPLICATE_KEY",tag,f"duplicate keys {dup}"))
        fb_tag=resolve(fb) if isinstance(fb,str) else None
        if fb_tag is not None and _canonical(fb_tag)==_canonical(tag):
            issues.append(Issue("SELF_FALLBACK",tag,"locale falls back to itself"))
        elif fb is not None and fb_tag is None:
            issues.append(Issue("UNKNOWN_FALLBACK",tag,f"fallback {fb!r} not in locales"))
        norm[tag]=(fb_tag,set(keys))
    # Memoized chain outcome: (terminal_tag_or_None, cycle_tag_or_None).
    outcome={}
    def chain_outcome(tag):
        path=[]; seen=set(); cur=tag
        while True:
            if cur is None:
                result=(path[-1] if path else None,None); break
            if cur in outcome:
                result=outcome[cur]; break
            if cur in seen:
                result=(None,cur); break
            seen.add(cur); path.append(cur); cur=norm[cur][0]
        for t in path: outcome.setdefault(t,result)
        return outcome[tag]
    default_keys=norm[default_tag][1] if default_tag else set()
    for tag in locales:
        terminal,cycle=chain_outcome(tag)
        if cycle:
            issues.append(Issue("FALLBACK_CYCLE",tag,f"cycle via {cycle}")); continue
        if default_tag and terminal!=default_tag:
            issues.append(Issue("CHAIN_NOT_TO_DEFAULT",tag,f"chain ends at {terminal}, not {default_tag}"))
            if tag!=default_tag:
                resolved=set(); cur=tag; guard=set()
                while cur is not None and cur not in guard:
                    guard.add(cur); resolved|=norm[cur][1]; cur=norm[cur][0]
                for k in sorted(default_keys-resolved):
                    issues.append(Issue("UNRESOLVABLE_KEY",tag,f"default key {k!r} not provided by broken chain"))
    return issues

class DuplicateJSONKey(ValueError):
    pass

def _no_duplicates(pairs):
    obj={}
    for k,v in pairs:
        if k in obj: raise DuplicateJSONKey(k)
        obj[k]=v
    return obj

def parse_registry(text):
    return json.loads(text,object_pairs_hook=_no_duplicates)

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("path",help="fallback registry JSON file")
    a=p.parse_args(argv)
    path=Path(a.path)
    if not path.is_file():
        print(f"MISSING_FILE {a.path}: not found"); return 1
    try: data=parse_registry(path.read_text(encoding="utf-8"))
    except DuplicateJSONKey as e:
        print(f"DUPLICATE_JSON_KEY {a.path}: duplicate object key {e.args[0]!r}"); return 1
    except Exception as e:
        print(f"INVALID_JSON {a.path}: {e}"); return 1
    issues=check(data)
    for i in issues: print(i)
    print(f"{'FAIL' if issues else 'OK'}: {len(issues)} issue(s)")
    return 1 if issues else 0

if __name__=="__main__": sys.exit(main())
