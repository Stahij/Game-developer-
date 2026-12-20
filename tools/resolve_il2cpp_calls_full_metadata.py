#!/usr/bin/env python3
"""Resolve direct ARM64 BL targets against the complete Il2CppDumper ScriptMethod table."""
from __future__ import annotations

import argparse
import collections
import csv
import json
import re
from pathlib import Path

SECTION = re.compile(r"^## (.+) @ 0x([0-9a-fA-F]+)$")
INSTRUCTION = re.compile(r"^\\s*([0-9a-fA-F]+):\\s+[0-9a-fA-F]+\\s+bl\\s+0x([0-9a-fA-F]+)")


def build_address_index(methods: list[dict[str, object]]) -> dict[int, list[str]]:
    """Keep every metadata symbol at an address instead of silently overwriting aliases."""
    index: dict[int, list[str]] = collections.defaultdict(list)
    for item in methods:
        address = int(item.get("Address", 0) or 0)
        name = str(item.get("Name", "") or "")
        if address and name and name not in index[address]:
            index[address].append(name)
    return dict(index)


def analyze(metadata: dict[str, object], disassembly_text: str) -> tuple[list[dict[str, object]], dict[str, object]]:
    methods = metadata.get("ScriptMethod")
    if not isinstance(methods, list):
        raise ValueError("metadata must contain a ScriptMethod array")
    address_index = build_address_index(methods)
    selected = {
        int(match.group(2), 16): match.group(1)
        for match in SECTION.finditer(disassembly_text)
    }
    current: tuple[int, str] | None = None
    edges: list[dict[str, object]] = []
    for line in disassembly_text.splitlines():
        section = SECTION.match(line)
        if section:
            current = (int(section.group(2), 16), section.group(1))
            continue
        instruction = INSTRUCTION.match(line)
        if instruction and current:
            target = int(instruction.group(2), 16)
            candidates = address_index.get(target, [])
            if target in selected:
                classification = "selected_batch_method"
            elif len(candidates) == 1:
                classification = "metadata_method"
            elif len(candidates) > 1:
                classification = "ambiguous_metadata_address"
            else:
                classification = "non_metadata_target"
            edges.append({
                "source_address": hex(current[0]),
                "source_method": current[1],
                "instruction_address": hex(int(instruction.group(1), 16)),
                "target_address": hex(target),
                "target_method": candidates[0] if len(candidates) == 1 else "",
                "target_method_candidates": json.dumps(candidates, ensure_ascii=False),
                "classification": classification,
            })
    counts = collections.Counter(str(edge["classification"]) for edge in edges)
    target_counts = collections.Counter(
        str(edge["target_method"]) for edge in edges if edge["target_method"]
    )
    unique_targets = {str(edge["target_address"]) for edge in edges}
    metadata_targets = {
        str(edge["target_address"]) for edge in edges
        if edge["classification"] in ("metadata_method", "selected_batch_method", "ambiguous_metadata_address")
    }
    summary: dict[str, object] = {
        "metadata_method_records": len(methods),
        "metadata_unique_nonzero_addresses": len(address_index),
        "metadata_duplicate_address_count": sum(len(names) > 1 for names in address_index.values()),
        "metadata_records_at_duplicate_addresses": sum(len(names) for names in address_index.values() if len(names) > 1),
        "selected_batch_methods": len(selected),
        "direct_bl_calls": len(edges),
        "unique_bl_targets": len(unique_targets),
        "target_classification": dict(counts),
        "unique_metadata_targets": len(metadata_targets),
        "unique_metadata_targets_outside_batch": len({
            str(edge["target_address"]) for edge in edges
            if edge["classification"] in ("metadata_method", "ambiguous_metadata_address")
        }),
        "unique_ambiguous_metadata_targets": len({
            str(edge["target_address"]) for edge in edges
            if edge["classification"] == "ambiguous_metadata_address"
        }),
        "unique_non_metadata_targets": len({
            str(edge["target_address"]) for edge in edges
            if edge["classification"] == "non_metadata_target"
        }),
        "most_called_metadata_methods": [
            {"method": name, "calls": count} for name, count in target_counts.most_common(50)
        ],
    }
    return edges, summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path, help="Il2CppDumper script.json")
    parser.add_argument("disassembly", type=Path, help="Batch disassembly markdown")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    metadata = json.loads(args.metadata.read_text(encoding="utf-8"))
    disassembly_text = args.disassembly.read_text(encoding="utf-8", errors="replace")
    edges, summary = analyze(metadata, disassembly_text)
    args.out.mkdir(parents=True, exist_ok=True)
    fields = [
        "source_address", "source_method", "instruction_address", "target_address",
        "target_method", "target_method_candidates", "classification",
    ]
    with (args.out / "full-metadata-call-edges.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(edges)
    (args.out / "full-metadata-call-graph-summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
