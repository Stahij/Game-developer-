#!/usr/bin/env python3
"""Compare Il2CppDumper script.json method maps and intersect methods with native diff ranges."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from typing import Any

DEFAULT_CLASSES = ["Player", "Ship", "ShipControl", "ShipAI", "ShipsManager",
                   "Cargo", "CargoHold", "Manifest", "IndependentMissionShip"]

def load_methods(path: Path) -> dict[str, dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or not isinstance(payload.get("ScriptMethod"), list):
        raise ValueError(f"{path}: missing ScriptMethod array")
    result = {}
    for item in payload["ScriptMethod"]:
        name, address = item.get("Name"), item.get("Address")
        if isinstance(name, str) and isinstance(address, int):
            result[name] = {"address": address, "signature": item.get("Signature", "")}
    return result

def compare_method_maps(original: dict[str, dict[str, Any]], modified: dict[str, dict[str, Any]],
                        classes: list[str], ranges: list[tuple[int, int]]) -> dict[str, Any]:
    by_class = {}
    for class_name in classes:
        prefix = class_name + "$$"
        left = {n: v for n, v in original.items() if n.startswith(prefix)}
        right = {n: v for n, v in modified.items() if n.startswith(prefix)}
        common = sorted(left.keys() & right.keys())
        changed = [n for n in common if left[n]["address"] != right[n]["address"]]
        by_class[class_name] = {
            "original_methods": len(left), "modified_methods": len(right),
            "common_methods": len(common), "address_changed": len(changed),
            "added": sorted(right.keys() - left.keys()), "removed": sorted(left.keys() - right.keys()),
            "changed": [{"name": n, "original_va": hex(left[n]["address"]),
                         "modified_va": hex(right[n]["address"])} for n in changed]}
    overlaps = [{"name": n, "address": hex(v["address"])} for n, v in original.items()
                if any(start <= v["address"] < end for start, end in ranges)]
    return {"classes": by_class, "method_entries_in_changed_ranges": overlaps}

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path); parser.add_argument("modified", type=Path)
    parser.add_argument("--native-diff", type=Path)
    parser.add_argument("--classes", nargs="+", default=DEFAULT_CLASSES)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    ranges = []
    if args.native_diff:
        native = json.loads(args.native_diff.read_text(encoding="utf-8"))
        for region in native["sections"][".text"]["regions"]:
            ranges.append((int(region["start_va"], 16), int(region["end_va_exclusive"], 16)))
    report = compare_method_maps(load_methods(args.original), load_methods(args.modified),
                                 args.classes, ranges)
    rendered = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
