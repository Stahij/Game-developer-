#!/usr/bin/env python3
"""Build a non-overlapping global IL2CPP method coverage map from script.json."""
from __future__ import annotations
import argparse, collections, csv, json, re
from pathlib import Path

RULES = [
    ("game_player_progression", (r"Player", r"Experience", r"Skill", r"Upgrade", r"Achievement", r"Level")),
    ("game_naval_combat", (r"Ship", r"Cannon", r"Battery", r"Sail", r"Projectile", r"Damage", r"Battle", r"Fight", r"Board")),
    ("game_world_navigation", (r"OpenWorld", r"Map", r"Location", r"Island", r"Sea", r"Port", r"Town", r"Weather", r"Navigation")),
    ("game_missions_quests", (r"Mission", r"Quest", r"Task", r"Contract", r"Objective", r"Job")),
    ("game_economy_trade", (r"Trade", r"Cargo", r"Market", r"Price", r"Buy", r"Sell", r"Store", r"Goods", r"Economy")),
    ("game_persistence", (r"Save", r"Load", r"CloudSave", r"Persistent", r"Profile", r"PlayerPrefs")),
    ("game_multiplayer", (r"Multiplayer", r"Network", r"Lobby", r"Room", r"Party", r"Server", r"Client")),
    ("game_presentation", (r"Menu", r"Window", r"Panel", r"Button", r"Dialog", r"Screen", r"UI", r"Hud", r"Audio", r"Camera", r"Animation")),
]
FRAMEWORK = ("System", "Microsoft", "UnityEngine", "UnityEditor", "Google", "Facebook", "Firebase", "PlayFab", "Newtonsoft", "TMPro", "DG.")

def split_name(symbol: str):
    left = symbol.split("$$", 1)[0]
    parts = left.split(".")
    owner = parts[-2] if len(parts) > 1 else parts[0]
    namespace = ".".join(parts[:-2]) if len(parts) > 2 else (parts[0] if len(parts) == 2 else "")
    return owner, namespace

def owner_from_name(name: str) -> str:\n    return name.split("$", 1)[0].rsplit(".", 1)[-1]\n\ndef classify(name: str, namespace: str) -> str:
    if namespace.startswith(FRAMEWORK) or name.startswith(FRAMEWORK):
        return "framework_or_sdk"
    full = (namespace + "." + owner_from_name(name)).strip(".")
    for category, patterns in RULES:
        if any(re.search(pattern, full, re.I) for pattern in patterns):
            return category
    if namespace.startswith(("HNG", "Homenet", "HomeNet")) or re.search(r"pirate|homenet|hng", full, re.I):
        return "game_other_or_vendor"
    return "unclassified"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("script_json", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    data = json.loads(args.script_json.read_text(encoding="utf-8"))
    methods = data.get("ScriptMethod", [])
    args.out.mkdir(parents=True, exist_ok=True)
    counts = collections.Counter()
    classes = collections.defaultdict(collections.Counter)
    namespaces = collections.defaultdict(collections.Counter)
    rows = []
    for method in methods:
        symbol = method.get("Name", "")
        owner, namespace = split_name(symbol)
        category = classify(symbol, namespace)
        counts[category] += 1
        classes[category][owner] += 1
        namespaces[category][namespace] += 1
        rows.append((f"0x{int(method.get('Address', 0)):X}", category, namespace, owner,
                     symbol, method.get("Signature", ""), method.get("TypeSignature", "")))
    rows.sort(key=lambda row: (row[1], row[2], row[3], row[4], row[0]))
    with (args.out / "method-coverage.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\\t", lineterminator="\\n")
        writer.writerow(["rva", "category", "namespace", "class_guess", "symbol", "signature", "type_signature"])
        writer.writerows(rows)
    total = len(methods)
    summary = {
        "method_records": total,
        "with_native_address": sum(bool(method.get("Address")) for method in methods),
        "unique_symbols": len({method.get("Name", "") for method in methods}),
        "classification_is_heuristic": True,
        "categories": {},
    }
    for category, count in sorted(counts.items()):
        summary["categories"][category] = {
            "method_records": count,
            "share_percent": round(count * 100 / total, 2) if total else 0,
            "distinct_class_guesses": len(classes[category]),
            "top_classes": [{"class": name, "methods": amount} for name, amount in classes[category].most_common(30)],
            "top_namespaces": [{"namespace": name or "(global)", "methods": amount}
                               for name, amount in namespaces[category].most_common(20)],
        }
    (args.out / "coverage-summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    print(json.dumps({"method_records": total,
                      "categories": {key: value["method_records"] for key, value in summary["categories"].items()}},
                     ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
