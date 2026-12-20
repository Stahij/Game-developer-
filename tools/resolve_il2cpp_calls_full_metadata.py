#!/usr/bin/env python3
"""Resolve direct ARM64 BL targets against the complete Il2CppDumper ScriptMethod table."""
from __future__ import annotations
import argparse, collections, csv, json, re
from pathlib import Path

SECTION = re.compile(r"^## (.+) @ 0x([0-9a-fA-F]+)$")
INSTRUCTION = re.compile(r"^\s*([0-9a-fA-F]+):\s+[0-9a-fA-F]+\s+bl\s+0x([0-9a-fA-F]+)")

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path, help="Il2CppDumper script.json")
    parser.add_argument("disassembly", type=Path, help="Batch disassembly markdown")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    metadata = json.loads(args.metadata.read_text(encoding="utf-8"))
    methods = metadata["ScriptMethod"]
    address_to_method = {int(item["Address"]): item["Name"] for item in methods if int(item["Address"]) != 0}
    selected: dict[int, str] = {int(match.group(2), 16): match.group(1) for match in SECTION.finditer(args.disassembly.read_text(encoding="utf-8", errors="replace"))}
    current: tuple[int, str] | None = None
    edges: list[dict[str, object]] = []
    for line in args.disassembly.read_text(encoding="utf-8", errors="replace").splitlines():
        section = SECTION.match(line)
        if section:
            current = (int(section.group(2), 16), section.group(1))
            continue
        instruction = INSTRUCTION.match(line)
        if instruction and current:
            target = int(instruction.group(2), 16)
            metadata_name = address_to_method.get(target)
            selected_name = selected.get(target)
            classification = "selected_batch_method" if selected_name else "metadata_method" if metadata_name else "non_metadata_target"
            edges.append({
                "source_address": hex(current[0]), "source_method": current[1],
                "instruction_address": hex(int(instruction.group(1), 16)),
                "target_address": hex(target), "target_method": metadata_name or "",
                "classification": classification,
            })
    counts = collections.Counter(str(edge["classification"]) for edge in edges)
    target_counts = collections.Counter(str(edge["target_method"]) for edge in edges if edge["target_method"])
    unique_targets = {str(edge["target_address"]) for edge in edges}
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "full-metadata-call-edges.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(edges[0]) if edges else [
            "source_address", "source_method", "instruction_address", "target_address", "target_method", "classification"])
        writer.writeheader()
        writer.writerows(edges)
    summary = {
        "metadata_method_records": len(methods),
        "metadata_unique_nonzero_addresses": len(address_to_method),
        "selected_batch_methods": len(selected),
        "direct_bl_calls": len(edges),
        "unique_bl_targets": len(unique_targets),
        "target_classification": dict(counts),
        "unique_metadata_targets": len({str(e["target_address"]) for e in edges if e["target_method"]}),
        "unique_metadata_targets_outside_batch": len({str(e["target_address"]) for e in edges if e["target_method"] and e["classification"] == "metadata_method"}),
        "unique_non_metadata_targets": len({str(e["target_address"]) for e in edges if e["classification"] == "non_metadata_target"}),
        "most_called_metadata_methods": [{"method": name, "calls": count} for name, count in target_counts.most_common(50)],
    }
    (args.out / "full-metadata-call-graph-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
