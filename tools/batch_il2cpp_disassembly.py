#!/usr/bin/env python3
"""Batch-disassemble selected IL2CPP methods with one objdump process per address window."""
from __future__ import annotations
import argparse, json, re, shutil, subprocess
from collections import defaultdict
from pathlib import Path
LINE = re.compile(r"^\\s*([0-9a-fA-F]+):\\s+")
def read_methods(path):
    data=json.loads(path.read_text(encoding="utf-8")); methods=data.get("ScriptMethod")
    if not isinstance(methods,list): raise ValueError("script.json has no ScriptMethod array")
    return sorted((m for m in methods if isinstance(m.get("Address"),int) and isinstance(m.get("Name"),str)),key=lambda m:m["Address"])
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("elf",type=Path); ap.add_argument("script_json",type=Path)
    ap.add_argument("--classes",nargs="+",required=True); ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--window",type=lambda x:int(x,0),default=0x10000)
    ap.add_argument("--max-bytes",type=lambda x:int(x,0),default=0x4000)
    ap.add_argument("--objdump",default=shutil.which("llvm-objdump") or "llvm-objdump")
    args=ap.parse_args()
    if not args.elf.is_file() or not args.script_json.is_file(): ap.error("ELF and script.json must exist")
    methods=read_methods(args.script_json)
    selected=[m for m in methods if m["Name"].startswith(tuple(c+"$$" for c in args.classes))]
    if not selected: ap.error("no methods matched requested class prefixes")
    addresses=sorted({m["Address"] for m in methods})
    next_addr={a:addresses[i+1] if i+1<len(addresses) else a+args.max_bytes for i,a in enumerate(addresses)}
    windows=defaultdict(list)
    for m in selected: windows[(m["Address"]//args.window)*args.window].append(m)
    args.out.parent.mkdir(parents=True,exist_ok=True); count=0
    with args.out.open("w",encoding="utf-8") as out:
        out.write("# Batched native disassembly\\n\\n")
        for base,group in sorted(windows.items()):
            proc=subprocess.run([args.objdump,"-d",f"--start-address=0x{base:x}",f"--stop-address=0x{base+args.window:x}",str(args.elf)],check=True,text=True,capture_output=True)
            decoded=[]
            for line in proc.stdout.splitlines():
                match=LINE.match(line)
                if match: decoded.append((int(match.group(1),16),line))
            for m in group:
                start=m["Address"]; stop=min(next_addr[start],start+args.max_bytes,base+args.window)
                body=[line for address,line in decoded if start<=address<stop]; count+=len(body)
                out.write(f"## {m['Name']} @ 0x{start:x}\\nSignature: {m.get('Signature','')}\\n\\n")
                out.write(("\\n".join(body) if body else "; no decoded instructions in bounded range")+"\\n\\n")
    print(json.dumps({"selected_methods":len(selected),"address_windows":len(windows),"objdump_processes":len(windows),"instructions":count,"output":str(args.out)},indent=2))
if __name__=="__main__": main()
