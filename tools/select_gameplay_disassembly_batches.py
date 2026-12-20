#!/usr/bin/env python3
"""Select broad, non-framework gameplay class batches from original IL2CPP metadata."""
from __future__ import annotations
import argparse, collections, json, re
from pathlib import Path
from build_global_coverage import split_symbol, classify

GROUPS = {
    "persistence_progression": {"game_persistence", "game_player_progression"},
    "economy_trade": {"game_economy_trade"},
    "missions_quests": {"game_missions_quests"},
    "naval_world": {"game_naval_combat", "game_world_navigation"},
}
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("script_json", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--groups", nargs="+", choices=sorted(GROUPS), default=list(GROUPS))
    ap.add_argument("--min-methods", type=int, default=1)
    args = ap.parse_args()
    payload = json.loads(args.script_json.read_text(encoding="utf-8"))
    methods = payload.get("ScriptMethod")
    if not isinstance(methods, list):
        raise ValueError("missing ScriptMethod array")
    result = {}
    for group in args.groups:
        counts = collections.Counter()
        samples = collections.defaultdict(list)
        addresses = collections.defaultdict(list)
        for method in methods:
            symbol = method.get("Name", "")
            owner, namespace = split_symbol(symbol)
            if classify(owner, namespace) not in GROUPS[group]:
                continue
            if not owner:
                continue
            class_prefix = f"{namespace}.{owner}" if namespace else owner
            counts[class_prefix] += 1
            if len(samples[class_prefix]) < 8:
                samples[class_prefix].append(symbol)
            address = method.get("Address", 0)
            if isinstance(address, int) and address:
                addresses[class_prefix].append(address)
        selected = []
        for owner, count in counts.most_common():
            if count < args.min_methods:
                continue
            selected.append({
                "class": owner, "class_prefix": owner + "$$", "method_records": count,
                "min_address": hex(min(addresses[owner])) if addresses[owner] else None,
                "max_address": hex(max(addresses[owner])) if addresses[owner] else None,
                "sample_methods": samples[owner],
            })
        result[group] = {"class_count": len(selected), "method_records": sum(x["method_records"] for x in selected), "classes": selected}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps({"source_method_records": len(methods), "heuristic_categories": True, "groups": result}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: {"class_count": v["class_count"], "method_records": v["method_records"]} for k, v in result.items()}, indent=2))
if __name__ == "__main__":
    main()
