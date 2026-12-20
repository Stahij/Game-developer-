#!/usr/bin/env python3
"""Summarize native ARM64 control-flow evidence for the world/AI subsystem."""
import argparse
import collections
import re
from pathlib import Path

HEADER = re.compile(r"^; ===== (.*?) RVA=0x([0-9a-f]+) signature: (.*?) =====$")
INSN = re.compile(r"^\s*([0-9a-f]+):\s+\S+\s+(.+)$")
CALL = re.compile(r"\bbl\s+0x([0-9a-f]+)")
BRANCH = re.compile(r"\b(?:b\.[a-z]+|cbz|cbnz|tbz|tbnz)\b")

def parse(path):
    methods, current = [], None
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        match = HEADER.match(line)
        if match:
            if current:
                methods.append(current)
            current = {"name": match.group(1), "rva": int(match.group(2), 16),
                       "signature": match.group(3), "instructions": 0,
                       "calls": [], "branches": 0, "addresses": []}
            continue
        if current:
            ins = INSN.match(line)
            if ins:
                current["instructions"] += 1
                current["addresses"].append(int(ins.group(1), 16))
                current["calls"].extend(int(x, 16) for x in CALL.findall(ins.group(2)))
                current["branches"] += len(BRANCH.findall(ins.group(2)))
    if current:
        methods.append(current)
    return methods

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("assembly")
    ap.add_argument("--out", default="world-ai-control-flow-stage10.md")
    args = ap.parse_args()
    methods = parse(args.assembly)
    by_rva = {m["rva"]: m for m in methods}
    by_name = {m["name"]: m for m in methods}
    edges = collections.Counter()
    inbound = collections.Counter()
    for m in methods:
        for target in m["calls"]:
            if target in by_rva:
                edges[(m["name"], by_rva[target]["name"])] += 1
                inbound[target] += 1
    total_ins = sum(m["instructions"] for m in methods)
    total_calls = sum(len(m["calls"]) for m in methods)
    total_branches = sum(m["branches"] for m in methods)
    lines = [
        "# The Pirate: Caribbean Hunt — world/AI native control-flow audit (stage 10)", "",
        "## Dataset and method",
        "",
        f"- Methods parsed: **{len(methods)}**",
        f"- ARM64 instructions: **{total_ins:,}**",
        f"- Direct BL call instructions: **{total_calls:,}**",
        f"- Conditional/unconditional branch instructions: **{total_branches:,}**",
        f"- Calls whose destination exactly matches another selected method entry: **{sum(edges.values())}**",
        "",
        "The source is the original ARM64 disassembly generated from the matching `libil2cpp.so` and IL2CPP metadata. Counts are static instruction counts, not runtime execution counts. The edge list only includes direct BL targets that exactly equal a selected method RVA; indirect virtual/interface calls and calls into unselected Unity/runtime methods are not represented.",
        "",
        "## Largest native method bodies",
        "",
        "| Method | RVA | Instructions | Direct calls | Branches |",
        "|---|---:|---:|---:|---:|",
    ]
    for m in sorted(methods, key=lambda x: x["instructions"], reverse=True)[:35]:
        lines.append(f"| `{m['name']}` | `0x{m['rva']:x}` | {m['instructions']} | {len(m['calls'])} | {m['branches']} |")
    lines += ["", "## Verified direct internal call edges", "",
              "| Caller | Callee | BL sites |", "|---|---|---:|"]
    for (caller, callee), count in sorted(edges.items(), key=lambda x: (-x[1], x[0])):
        lines.append(f"| `{caller}` | `{callee}` | {count} |")
    if not edges:
        lines.append("| No exact-entry internal BL edges found | — | 0 |")
    lines += ["", "## Per-method control-flow metrics", "",
              "| Method | RVA | Instructions | Calls | Branches | Internal callees |",
              "|---|---:|---:|---:|---:|---:|"]
    for m in sorted(methods, key=lambda x: x["rva"]):
        callees = sorted({by_rva[t]["name"] for t in m["calls"] if t in by_rva})
        lines.append(f"| `{m['name']}` | `0x{m['rva']:x}` | {m['instructions']} | {len(m['calls'])} | {m['branches']} | {', '.join('`'+x+'`' for x in callees) or '—'} |")
    lines += [
        "",
        "## Interpretation limits",
        "",
        "1. A large instruction count indicates a large native body, not necessarily high gameplay importance.",
        "2. Branch count is a syntactic count; it does not identify mutually exclusive paths or prove which paths execute.",
        "3. Exact direct-call edges are conservative. ARM64 indirect calls through vtables, delegates, function pointers and IL2CPP runtime helpers are omitted.",
        "4. Unity callbacks, coroutines and compiler-generated iterator methods can split one logical behavior across multiple native bodies.",
        "5. The assembly is native code, not reconstructed C#. The report does not claim source-level names for stripped locals or original comments.",
        "",
        "## What this adds to the reconstruction",
        "",
        "The earlier stages established method names, signatures, offsets and selected behavior. This audit adds a reproducible quantitative view of native body size and direct intra-subsystem call edges, and records every parsed method's control-flow metrics. It identifies the large bodies that deserve manual branch-by-branch reconstruction first.",
        "",
        "**Priority for the next pass:** `Map.FillMap`, `Map.FillShipsList`, `ShipAI.Update`, `OpenWorldGenerator.Update`, `OpenWorldGenerator.OtherShip`, `OpenWorldGenerator.GenerateTreasureIsland`, and `Map.InitLocations` are the largest native bodies in this selected set.",
        "",
    ]
    Path(args.out).write_text("\n".join(lines), encoding="utf-8")
    print(f"{len(methods)} methods; {total_ins} instructions; {total_calls} calls; {len(edges)} direct internal edges")

if __name__ == "__main__":
    main()
