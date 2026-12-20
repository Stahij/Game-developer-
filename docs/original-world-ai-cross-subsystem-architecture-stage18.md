# World AI and simulation: cross-subsystem architecture inventory (stage 18)

## Purpose

This stage broadens the investigation from individual procedural-generation routines to the major systems that jointly produce the living game world. The evidence base is the IL2CPP metadata dump `dump.cs` for the supplied ARM64 build, cross-checked against previously inspected native code. This is an architecture and investigation map, not a claim that every listed method has been reverse-engineered.

## Scope and evidence level

The class and method counts below are metadata inventory counts: the number of RVA-bearing method entries in the corresponding class block in the dump. They are not counts of successfully reconstructed algorithms. Method names and signatures are preserved as exposed by the dump. Native control flow is considered established only where a separate disassembly report documents it.

## Major systems

| System | Classes / evidence in metadata | What the subsystem appears to own | Current confidence |
|---|---|---|---|
| World lifecycle and population | `OpenWorld`, `OpenWorldGenerator` (23 method entries) | Activation, initial world generation, runtime updates, towns/islands/treasure islands/wrecks/reefs, other ships and player-ship checks | Mixed: several generator methods have native analysis; full dependency graph incomplete |
| Factions and diplomacy | `Party` (22), `Pirates` (6), `TownsParty` (3) | Party identity, player/network party classification, friend relations, nation/pirate classification, party selection and presentation | Metadata-backed; native behavior not yet comprehensively reconstructed |
| Ship AI and encounter selection | `ShipAI` (21), `ShipsManager` (45) | AI state/behavior, target selection, ship lookup, enemy-party filtering, ship management and encounter support | Partial native reconstruction exists for ShipAI.Update, SetBehaviour, CheckTarget and selected ShipsManager lookups |
| Jobs and side quests | `Job` (39), `SideQuestsManager` (99), escort iterator state machines under `OpenWorldGenerator` | Job generation/checking/text, passenger/cure/escort/cargo/smuggling/attack/protection/capture job types, side-quest orchestration and mission restart | Broad metadata inventory; only selected escort coroutine paths have native analysis |
| Main mission framework | `Mission` (15), `MissionManagerNew` (5), numerous `Mission_*` classes | Mission data, rumor/mission selection, mission startup and mission-specific actors/objectives | Metadata-backed; class-by-class native reconstruction remains |
| Map and spatial queries | `Map` (66), `Location` (21), location-generation classes | Location initialization, map filling, location lookup, distance calculation, spatial mapping and location-specific generation | Partial native analysis for FillMap, InitLocations, GetLocation and distance overloads |
| Weather and environmental state | `Weather` (10) | Wind direction/strength, sun direction/color, storm/rain/darkness and time-dependent changes | Update disassembled; complete state transition model not yet proven |
| Task orchestration | `TaskManager` (11) | Task lifecycle and coordination (exact semantics require method-level analysis) | Metadata only |
| Procedural terrain and settlement visuals | `IslandGenerator`, `ShoreGenerator`, `TownGenerator` | Island and shore meshes, height fields, settlement structures and related scene generation | Detailed but narrow native analysis in stages 14–17; now treated as one supporting branch, not the whole direction |

## Evidence-backed facts already established

### World population and runtime update

- `OpenWorldGenerator.Generate` is at RVA `0x17B17E4`; `Update` is at `0x17B3654`.
- The metadata exposes distinct operations for town, island, treasure-island, wreck and reef generation, plus `OtherShip`, `CheckShips` and `CheckPlayerShips`.
- Prior native analysis of `Update` identified distance gating and timer/random-driven branches for world-object and ship-related updates. The exact full population policy remains unresolved.

### Factions and ship behavior

- `Party` exposes explicit operations for friend relations, player/network-player classification, random party selection, enemy-party selection, pirate/nation classification and party names.
- `ShipAI` exposes behavior selection and coroutine families for collision, distance-from-start-point, target checks and escape.
- Native analysis already established that `ShipAI.CheckTarget` uses `ShipsManager.FindNearestShipEnemyParty` on one path and applies a randomized delay; `ShipAI.Update` invokes steering and duty-related logic.
- This supports a concrete cross-system dependency to investigate: ship AI decisions depend on party classification and ship-manager target queries. The exact diplomacy matrix and all target filters are not yet reconstructed.

### Jobs, side quests and missions

- `Job` has separate generation and validation methods for passenger, cure, escort, cargo, attack-town, protect-town, smuggling and capture-ship jobs, plus text/location formatting and state accessors.
- `SideQuestsManager` is a large subsystem (99 metadata method entries), and the dump exposes startup and restart coroutine state machines.
- `MissionManagerNew` exposes `Rummors` and `AddMission`; the metadata also contains many mission-specific classes such as attack, cargo, escort-related, intercept, protect-town, siege and smuggler mission implementations.
- The metadata proves the breadth and separation of these mission types, but does not by itself prove their selection probabilities, completion rules or persistence behavior.

### Spatial and environmental systems

- `Map` contains 66 metadata method entries; native work has already identified `FillMap`, `InitLocations`, `GetLocation` and two distance overloads.
- `Weather.Update` is at RVA `0x1886010`; its fields include wind and sun state plus storm/rain/darkness-related state. Field presence alone does not establish how weather modifies ship handling or visibility.
- Island, shore and town generation are connected to the world/location layer, but mesh construction must not be mistaken for the higher-level rules that decide where and when locations appear.

## Cross-subsystem dependency hypotheses to test

These are investigation hypotheses, not yet proven complete call graphs:

1. `OpenWorldGenerator` → `Map/Location`: world population likely depends on location availability, spatial constraints and map state.
2. `OpenWorldGenerator` → `ShipsManager` → `ShipAI`: runtime ship population and target/encounter management likely converge on ship AI.
3. `ShipAI` → `Party`: enemy selection and target validity likely depend on party classification and friend/enemy relations.
4. `Job` → `Map/Location` and `MissionManagerNew/SideQuestsManager`: job generation and validation likely depend on available areas and mission state.
5. `Weather` → ship/navigation/combat systems: possible environmental influence must be demonstrated by native call sites or field reads/writes, not inferred from weather fields alone.

## Revised investigation plan

The next batches should be broad, multi-class passes. Each pass should cover several connected systems and produce:
- metadata inventory of fields, methods and iterator state machines;
- native disassembly for high-value entry points and decision methods;
- direct call edges and field read/write evidence;
- a conservative state/data-flow description;
- explicit unresolved questions.

Recommended order:

1. **Faction, ship and encounter loop:** Party/Pirates/TownsParty + ShipsManager + ShipAI. Reconstruct party relations, ship registration/removal, enemy selection, AI behavior transitions and encounter hand-off.
2. **World population and spatial rules:** OpenWorldGenerator + Map + Location classes. Reconstruct spawn eligibility, location selection, distance constraints, update cadence and object lifecycle.
3. **Jobs, side quests and mission lifecycle:** Job + SideQuestsManager + MissionManagerNew + representative Mission_* classes. Reconstruct generation, availability checks, activation, progress and completion.
4. **Navigation and environmental influence:** Weather + route/distance helpers + ship movement/combat call sites. Establish whether and how wind/weather affect simulation.
5. **Integrated world model:** connect the above into a single evidence-labelled graph and identify remaining gaps.

Procedural mesh details (palm placement, shoreline triangles, tangent generation) remain documented, but are no longer the next priority unless they reveal a dependency relevant to world simulation.

## Limitations

- IL2CPP metadata retains class, field and method metadata but not original C# source text, comments or original local-variable names.
- A method name is evidence of an exposed symbol, not proof of its complete semantics.
- Method-entry counts in this report are inventory counts only.
- The proposed dependency links are explicitly hypotheses until confirmed by native call instructions, field accesses or other direct evidence.
- This stage does not claim that all world AI or simulation behavior has been decompiled.

## Primary local evidence

- `/mnt/data/dumper_original/dump.cs` — IL2CPP metadata dump.
- `/mnt/data/dumper_original/script.json` — Il2CppDumper-Pro JSON metadata.
- `/mnt/data/original_work/native/libil2cpp.so` — original ARM64 native library.
- Prior repository reports stages 8–17 — subsystem inventory and selected native analyses.
