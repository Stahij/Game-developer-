#!/usr/bin/env python3
"""Extract gameplay-relevant identifiers from Il2CppDumper UTF-8 metadata strings."""
from __future__ import annotations
import argparse, collections, csv, hashlib, json, re
from pathlib import Path

CATEGORIES = {
    "economy_trade": ("cargo", "gold", "money", "price", "buy", "sell", "trade", "shop", "merchant", "market", "sku", "purchase", "discount"),
    "ship_management": ("ship", "fleet", "crew", "sailor", "cannon", "ammo", "upgrade", "repair", "shipyard", "hull", "sail"),
    "missions_quests": ("mission", "quest", "reward", "treasure", "escort", "transport", "rummor", "rumor", "objective"),
    "persistence": ("save", "load", "serialize", "persistent", "profile", "progress", "playerdata"),
}
SOURCE_PATH = re.compile(r"Assets[\\/]Scripts[\\/].+\\.cs$", re.I)

def extract(items: list[dict]) -> tuple[list[dict], dict]:
    rows = []
    for item in items:
        value = item.get("text")
        if not isinstance(value, str) or not value:
            continue
        lowered = value.lower()
        categories = [name for name, terms in CATEGORIES.items() if any(term in lowered for term in terms)]
        if not categories:
            continue
        rows.append({"offset": int(item.get("offset", 0)), "value": value,
                     "categories": ";".join(categories),
                     "is_source_path": bool(SOURCE_PATH.search(value))})
    counts = collections.Counter(category for row in rows for category in row["categories"].split(";"))
    summary = {"input_entries": len(items), "matched_entries": len(rows),
               "unique_values": len({row["value"] for row in rows}),
               "source_path_entries": sum(row["is_source_path"] for row in rows),
               "category_entries": dict(counts),
               "unique_values_by_category": {category: len({row["value"] for row in rows if category in row["categories"].split(";")}) for category in CATEGORIES}}
    return rows, summary

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    raw = args.input.read_bytes()
    payload = json.loads(raw)
    if not isinstance(payload, list):
        raise ValueError("metadata string input must be a JSON array")
    rows, summary = extract(payload)
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "gameplay-identifiers.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["offset", "categories", "is_source_path", "value"], delimiter="\\t")
        writer.writeheader()
        writer.writerows(rows)
    summary["input_sha256"] = hashlib.sha256(raw).hexdigest()
    (args.out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
