#!/usr/bin/env python3
"""Compare exported Windows .reg files without importing them."""
import argparse, json, sys
from pathlib import Path

def decode(data):
    if data.startswith(b"\xff\xfe"): return data[2:].decode("utf-16le", errors="replace")
    if data.startswith(b"\xfe\xff"): return data[2:].decode("utf-16be", errors="replace")
    return data.decode("utf-8-sig", errors="replace")

def parse_reg(text):
    result={}; current=None; lines=text.splitlines(); i=0
    while i<len(lines):
        line=lines[i].strip(); i+=1
        if not line or line.startswith(";") or line.lower().startswith("windows registry editor"): continue
        while line.endswith("\\") and i<len(lines):
            line=line[:-1]+lines[i].strip(); i+=1
        if line.startswith("[") and line.endswith("]"):
            current=line[1:-1]
            if current.startswith("-"): result.setdefault(current[1:], {"__deleted_key__":"true"})
            else: result.setdefault(current,{})
        elif current and "=" in line:
            name,value=line.split("=",1)
            name="(Default)" if name=="@" else name.strip('"')
            result.setdefault(current,{})[name]=value.strip()
    return result

def compare(left,right):
    changes=[]
    for key in sorted(set(left)|set(right)):
        if key not in left: changes.append({"kind":"key-added","key":key}); continue
        if key not in right: changes.append({"kind":"key-removed","key":key}); continue
        for name in sorted(set(left[key])|set(right[key])):
            a=left[key].get(name); b=right[key].get(name)
            if name not in left[key]: changes.append({"kind":"value-added","key":key,"name":name,"new":b})
            elif name not in right[key]: changes.append({"kind":"value-removed","key":key,"name":name,"old":a})
            elif a!=b: changes.append({"kind":"value-changed","key":key,"name":name,"old":a,"new":b})
    return changes

def self_test():
    a=parse_reg('[HKEY_CURRENT_USER\\Software\\Demo]\n"Mode"="old"\n@="default"')
    b=parse_reg('[HKEY_CURRENT_USER\\Software\\Demo]\n"Mode"="new"\n"Extra"=dword:00000001')
    kinds={x["kind"] for x in compare(a,b)}
    assert kinds=={"value-changed","value-added"}
    print("regdiff self-test: OK")

def main():
    p=argparse.ArgumentParser(description="Compare .reg exports as text data; never imports them.")
    p.add_argument("before",nargs="?"); p.add_argument("after",nargs="?")
    p.add_argument("--json",action="store_true"); p.add_argument("--self-test",action="store_true")
    a=p.parse_args()
    if a.self_test: self_test(); return 0
    if not a.before or not a.after: p.error("provide BEFORE.reg and AFTER.reg")
    try:
        left=parse_reg(decode(Path(a.before).read_bytes()))
        right=parse_reg(decode(Path(a.after).read_bytes()))
    except OSError as exc: print(f"regdiff: {exc}",file=sys.stderr); return 2
    changes=compare(left,right)
    if a.json: print(json.dumps(changes,indent=2))
    else:
        for x in changes: print(f'{x["kind"]:13} {x["key"]} {x.get("name","")}')
        print(f"{len(changes)} change(s)")
    return 0

if __name__=="__main__": raise SystemExit(main())
