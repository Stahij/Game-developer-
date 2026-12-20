# Stage 34 — integrated gameplay simulation model

## Objective

Combine the already recovered native and metadata evidence into one cross-subsystem model. This is an integration of prior findings, not a claim that the original native binary was newly disassembled in this stage.

## Runtime ownership model

| Runtime layer | Confirmed responsibility | Evidence |
|---|---|---|
| World population | `OpenWorldGenerator` creates and refreshes towns, islands, wrecks, reefs and other ships; its update path is distance- and timer-gated. | Stages 9–11, 18, 22 |
| World state | `Map` owns location collections, active location, hidden towns, treasure-island data and port/mission ship state. | Stages 18, 23 |
| Faction state | `Party` provides party identity and selection helpers; friend mapping is stored as a symmetric one-to-one mapping. | Stages 19–22 |
| Fleet registry | `ShipsManager` owns the global ship array and add/remove, party-count, enemy-query and target-selection operations. | Stages 19–22 |
| Per-ship control | `ShipAI` handles behavior state, target checks, escape/collision/distance coroutines and steering/update decisions. | Stages 9–12, 18–21 |
| Work/job layer | `Job` and task-related managers hold operational job state and generation/check paths. | Stages 18, 21, 22 |
| Narrative mission layer | `Mission` and `MissionManagerNew` handle mission records, spawning, mission starts, rumors and save/load-related methods. | Stages 21–24 |
| Sidequest content/runtime | `SideQuestsManager` loads XML-backed quest definitions and exposes completion handlers for multiple objective types. | Stages 23–24 |
| Procedural settlement geometry | `IslandGenerator`, `ShoreGenerator` and `TownGenerator` build island heightfields, shore geometry and town structures. | Stages 12, 14–17 |

## Cross-system flow reconstructed from evidence

1. **Population and geography:** `OpenWorldGenerator` is the population/update coordinator. It creates world entities and uses `Map` queries, while location records carry ownership, type, visibility and mission-related state.
2. **Faction and fleet state:** Party selection and friend relationships feed the global fleet registry. `ShipsManager` is the authoritative collection used by enemy and target queries; `ShipAI` consumes these queries for autonomous behavior.
3. **Jobs and missions:** Job generation/check paths are distinct from the mission and sidequest managers. The available evidence supports interaction between these systems, but not a single unified quest scheduler.
4. **Content and execution:** Sidequest definitions are represented through the `HNGquest.Project` / `ProjectItem` XML content pipeline. Runtime completion handlers cover sailing to a town, cargo transport, escort, town attack, wrong-area, and treasure objectives.
5. **Procedural environment:** Island, shore and town generators are separate geometry/content systems. Their recovered fields and native methods establish the generation pipeline, but not every parameter's gameplay meaning.

## Confirmed native anchors

| Component | Native RVA | Confirmed method or behavior |
|---|---:|---|
| `OpenWorldGenerator` | `0x17B17E4` | Generate |
| `OpenWorldGenerator` | `0x17B3654` | Update |
| `ShipAI` | `0x18062C4` | SetBehaviour |
| `ShipAI` | `0x1806D18` | Update |
| `ShipAI` | `0x1808FC8` | CheckTarget coroutine MoveNext |
| `ShipsManager` | `0x184474C` | FindNearestShipEnemyParty |
| `Map` | `0x1900E78` | GetLocation |
| `MissionManagerNew` | `0x1916120` | StartYielded coroutine MoveNext |
| `SideQuestsManager` | `0x184C254` | InitFromFiles |
| `HNGquest.Project` | `0x172A148` | Load |

These are RVAs recorded by the earlier ARM64 recovery stages, not absolute runtime addresses.

## High-confidence behavioral rules

- Enemy-ship selection excludes white-flag ships, the querying party and its mapped friend party; additional opaque helper predicates remain unresolved.
- Friend mapping is symmetric in the recovered Party logic.
- `ShipAI.CheckTarget` calls `ShipsManager.FindNearestShipEnemyParty` on its non-special path and uses a randomized delay in the observed coroutine.
- `ShipAI.SetBehaviour` contains distinct handling for behavior values 3 and 6; full enum labels are not recovered.
- World generation is not a one-shot operation: update logic includes separate generation, wreck, other-ship and reef paths with distance/timer gates.
- Mission and sidequest runtime paths are separate; do not conflate their state machines.

## Unresolved work that materially affects a faithful reconstruction

1. Resolve the remaining opaque predicates in enemy selection and ship eligibility.
2. Recover the full `ShipAI` behavior enum and every state transition, including coroutine completion/abort paths.
3. Trace all producers and consumers of `Job` and mission events to establish exact scheduling and lifecycle semantics.
4. Recover sidequest XML schemas, action dispatch and exact objective predicates from content plus native call sites.
5. Trace persistence serialization for player, map, fleet, jobs, missions and sidequests; existing method presence alone does not establish serialized field layout.
6. Expand beyond direct `BL` edges to indirect calls, virtual/interface dispatch, thunks and function-pointer tables.

## Evidence limitations

The model above consolidates stages 9–24 and 28–29. It separates confirmed ownership and call relationships from unresolved semantics. No new native numeric counts or claims of complete source recovery are introduced here. The original APK, `libil2cpp.so` and `script.json` are still required to generate fresh disassembly evidence for the expanded batches.
