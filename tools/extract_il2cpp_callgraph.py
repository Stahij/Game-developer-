#!/usr/bin/env python3
"""Extract method-level ARM64 BL edges from the batch disassembly markdown."""
from __future__ import annotations
import argparse, collections, csv, json, re
from pathlib import Path

HEADER = re.compile(r"^## (.+) @ 0x([0-9a-fA-F]+)$")
CALL = re.compile(r"\bbl\s+0x([0-9a-fA-F]+)")

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("disassembly", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    methods = []
    current = None
    for line in args.disassembly.read_text(encoding="utf-8", errors="replace").splitlines():
        header = HEADER.match(line)
        if header:
            current = {"name": header.group(1), "address": int(header.group(2), 16), "instruction_count": 0, "calls": []}
            methods.append(current)
            continue
        if current is None or not re.match(r"^\s*[0-9a-fA-F]+:", line):
            continue
        current["instruction_count"] += 1
        call = CALL.search(line)
        if call:
            current["calls"].append(int(call.group(1), 16))
    by_address = {m["address"]: m for m in methods}
    edges = []
    fan_in = collections.Counter()
    for method in methods:
        for target in method["calls"]:
            internal = target in by_address
            edges.append({"source": method["address"], "source_name": method["name"], "target": target,
                          "target_name": by_address[target]["name"] if internal else None, "internal_to_batch": internal})
            if internal:
                fan_in[target] += 1
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "call-edges.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=["source", "source_name", "target", "target_name", "internal_to_batch"])
        writer.writeheader()
        writer.writerows(edges)
    summary = {
        "methods": len(methods),
        "instructions": sum(m["instruction_count"] for m in methods),
        "direct_bl_calls": len(edges),
        "internal_edges": sum(e["internal_to_batch"] for e in edges),
        "external_or_unresolved_edges": sum(not e["internal_to_batch"] for e in edges),
        "highest_out_degree": [{"method": m["name"], "address": hex(m["address"]), "calls": len(m["calls"])}
                               for m in sorted(methods, key=lambda x: len(x["calls"]), reverse=True)[:30]],
        "highest_internal_in_degree": [{"method": by_address[a]["name"], "address": hex(a), "calls": n}
                                       for a, n in fan_in.most_common(30)],
    }
    (args.out / "call-graph-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ("methods", "instructions", "direct_bl_calls", "internal_edges", "external_or_unresolved_edges")}, indent=2))

if __name__ == "__main__":
    main()
