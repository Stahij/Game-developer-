#!/usr/bin/env python3
"""Generate a complete IL2CPP metadata inventory for the game's world/AI subsystem."""
import argparse
import collections
import json
from pathlib import Path

CLASSES = [
    "OpenWorldGenerator", "OpenWorld", "Map", "Location", "Location_MULTI",
    "Location_GenerateBase", "Location_GenerateIsland", "Location_GenerateTownIsland",
    "TownGenerator", "IslandGenerator", "Weather", "Pirates", "Party", "Job",
    "TaskManager", "SideQuestsManager", "ShipsManager", "ShipAI",
    "MissionManagerNew", "TownsParty", "RandomIsland", "IslandSailor",
    "Mission", "Mission_UI",
]

def class_name(method_name):
    return method_name.split("$$", 1)[0].rsplit(".", 1)[-1]

def generate(metadata_path, output_path):
    data = json.loads(Path(metadata_path).read_text(encoding="utf-8"))
    methods = data["ScriptMethod"]
    grouped = collections.defaultdict(list)
    for method in methods:
        grouped[class_name(method["Name"])].append(method)

    out = [
        "# The Pirate: Caribbean Hunt — World AI subsystem",
        "",
        f"Metadata records scanned: **{len(methods):,}**.",
        "This report inventories every method record for the declared game-class set.",
        "RVAs are image-relative addresses from the matching ARM64 libil2cpp.so, not file offsets.",
        "IL2CPP metadata does not retain original comments, local variable names or exact C# source layout.",
        "This is a metadata/API inventory, not a claim that all original C# source has been recovered.",
        "",
        "## Class method inventory",
        "",
    ]
    total = 0
    present = 0
    for name in CLASSES:
        rows = sorted(grouped.get(name, []), key=lambda item: item["Address"])
        if not rows:
            continue
        present += 1
        total += len(rows)
        out += [f"### {name} — {len(rows)} methods", "", "| RVA | Method | Native signature |", "|---:|---|---|"]
        for row in rows:
            method = row["Name"].split("$$", 1)[-1].replace("|", "\\|")
            signature = row["Signature"].replace("|", "\\|")
            out.append(f"| `0x{row['Address']:x}` | `{method}` | `{signature}` |")
        out.append("")
    out += [
        "## Reconstructed subsystem structure",
        "",
        "- **World lifecycle:** OpenWorld.Initialize/Active and OpenWorldGenerator Awake, OnEnable, Generate and Update.",
        "- **Procedural placement:** reef, town, island, treasure-island and wreck generation; free-point search; island tests; angle-based placement.",
        "- **Spatial model:** map initialization, location lookup, coordinate conversion, distance-in-miles, nearest location and mission-location selection.",
        "- **Settlement model:** base/island/town-island generators, town party updates and multiplayer location ownership.",
        "- **Ambient simulation:** Weather and wind changes.",
        "- **Faction/job simulation:** Pirates, Party, Job, TaskManager and SideQuestsManager.",
        "- **Autonomous fleets:** world ship checks, ShipsManager registry, enemy queries, fight/boarding selection and ShipAI behavior.",
        "- **Mission orchestration:** MissionManagerNew, mission classes and Mission_UI.",
        "",
        "## Control-flow map (subsystem-level)",
        "",
        "```text",
        "OpenWorld.Initialize -> OpenWorldGenerator.Generate/Update",
        "  -> GenerateTown / GenerateIslandLocation / GenerateTreasureIsland / GenerateWreck / GenerateReef",
        "  -> GetFreeRandomPointAround / GetRandomPointAround / IsPointOnIsland / TryCreateAtAngle",
        "  -> CheckShips / CheckPlayerShips / OtherShip / escort jobs",
        "Map.InitLocations / FillMap -> GetLocation / GetLocationPos / GetDistanceInMiles*",
        "  -> mission-location selectors / town-job selectors / treasure-island selectors",
        "Location generators -> TownGenerator / IslandGenerator / TownsParty",
        "Weather.ChangeWind",
        "ShipsManager registry -> enemy/nearest/fight/AI-fight target selection",
        "  -> ShipAI.SetBehaviour / CheckTarget / CheckDistanceFromStartPoint / Update / Fire",
        "MissionManagerNew + SideQuestsManager + Mission_*",
        "```",
        "",
        "The arrows show subsystem relationships. They are not asserted as a fully verified direct-call graph.",
        "",
        "## ShipAI behavior entry points",
        "",
        "| Method | RVA | Evidence-level interpretation |",
        "|---|---:|---|",
        "| SetBehaviour(int) | 0x18062c4 | Behavior transition entry point; enum labels remain unresolved. |",
        "| CheckTarget() | 0x1806af8 | Target acquisition coroutine. |",
        "| CheckDistanceFromStartPoint() | 0x1806a64 | Return-distance monitoring coroutine. |",
        "| CheckEscape() | 0x1806404 | Escape-related coroutine. |",
        "| BehaviourFollowAndAvoid(bool) | 0x1806470 | Follow/avoid toggle. |",
        "| CheckCollision() | 0x180647c | Collision-check coroutine. |",
        "| CastFire(int) | 0x1806510 | Firing-line test. |",
        "| StartFight()/EndFight() | 0x1806bb4/0x1806bc0 | Fight lifecycle. |",
        "| IsOnDuty() | 0x1806bc8 | Duty-state predicate. |",
        "| Update() | 0x1806d18 | Per-frame AI update. |",
        "| SailBackToStartPoint() | 0x1808140 | Return-navigation method. |",
        "| Fire(int) | 0x1808418 | AI firing entry point. |",
        "",
        "Previously validated native observations: ShipAI target offset 0x20, ship 0x28, type 0x30, ready 0x34, follow/avoid 0x44/0x48, fort avoidance 0x50, start point 0x68, attack distance 0x70, return flag 0x74 and boarding-fight flag 0x75. SetBehaviour has special handling for values 3 and 6; value 6 starts CheckEscape and normalizes the stored type. CheckTarget has a special path for type 5 and otherwise queries ShipsManager.FindNearestShipEnemyParty; its polling delay was observed as randomized 2–5 seconds.",
        "",
        "## World population and target selection",
        "",
        "- OpenWorldGenerator.CheckShips and CheckPlayerShips are world-level ship maintenance entry points; OtherShip(index) is a separate processing path.",
        "- ShipsManager exposes registration/removal, party filtering, enemy counting, alive-enemy checks, nearest-enemy selection, directional selection, boarding selection, fight selection and AI-fight selection.",
        "- FindNearestShipEnemyParty (0x184474c) filters candidates by party/enemy relationship and state before distance comparison.",
        "- FindShipToAIFight (0x184704c) uses more than nearest distance: native analysis observed party exclusions, liveness, world positions, forward vectors and ship-size constraints.",
        "- ShipAI.CastFire uses a physics query; the firing route reaches the ship/battery combat subsystem.",
        "",
        "## Completion boundary",
        "",
        "**Established:** metadata method inventory and signatures for the listed classes, RVAs, coroutine entry points, known ShipAI offsets and the native behavior observations above.",
        "",
        "**Not yet established:** all field meanings in map/world generators, every spawn probability and distribution, all town ownership/economy effects, complete weather equations, side-quest weights, every AI enum label and a fully verified call graph for all 552 methods.",
        "",
        "These unknowns are explicitly left unresolved rather than filled with guesses.",
        "",
        f"**Result:** {total} method records across {present} present classes in the declared subsystem boundary.",
        "",
    ]
    Path(output_path).write_text("\n".join(out), encoding="utf-8")
    return total, present

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("metadata")
    parser.add_argument("--out", default="world-ai-subsystem.md")
    args = parser.parse_args()
    count, classes = generate(args.metadata, args.out)
    print(f"Generated {count} methods across {classes} classes.")
