# Open-world population, fleets, jobs and mission integration (stage 22)

## Scope

This pass widens the investigation across the open-world runtime, ship population, faction selection, job generation/validation and mission escort flows. The source evidence is the supplied IL2CPP metadata dump (`dump.cs`) plus native control-flow facts already established in stages 9–13, 18–21. This report distinguishes metadata-backed API structure from native-confirmed behavior.

## 1. Open-world runtime is a population manager

The `OpenWorldGenerator` class (TypeDefIndex 3790) owns state for:
- map/shore dimensions and player start transform;
- update timers and previous generated location IDs;
- reefs and shore scene state;
- floating crates and survivor prefabs/timers;
- other ships and escort-related ship/party state;
- towns, hidden towns, islands, treasure islands and wrecks.

Its public method surface is broad:

| Method | RVA | Role |
|---|---:|---|
| `Generate` | `0x17B17E4` | Initial world generation |
| `Update` | `0x17B3654` | Runtime world update |
| `GenerateTown` | `0x17B20DC` | Town location/object creation |
| `GenerateIslandLocation` | `0x17B2818` | Island location/object creation |
| `GenerateTreasureIsland` | `0x17B2CEC` | Treasure island creation |
| `GenerateWreck` | `0x17B4350` | Wreck generation |
| `GenerateReef` | `0x17B4FE0` | Reef generation |
| `OtherShip` | `0x17B45FC` | Spawn/update other ships |
| `CheckShips` | `0x17B5580` | Ship population check |
| `CheckPlayerShips` | `0x17B5858` | Player-ship population check |
| `GetFreeRandomPointAround` | `0x17B1C24` | Find free spatial point |
| `IsPointOnIsland` | `0x17B5D90` | Island occupancy test |

The field layout shows that this component coordinates several categories of world entities, not just terrain generation. The timer fields and remembered location IDs indicate stateful generation across frames; prior native analysis of `Update` confirmed distance gating and timer/random branches for ship and world-object work. Exact spawn intervals and all probability distributions remain to be reconstructed.

## 2. Ship population and global registration form two layers

The world generator has its own `otherShipArr` and escort state, while `ShipsManager` owns the static global `Ship[] ships` registry. The manager exposes spawn, add/remove, party queries, enemy queries, target selection and counts.

This establishes two different responsibilities:
- `OpenWorldGenerator`: decides when/where world ships and other entities are generated or checked.
- `ShipsManager`: stores and queries the global live ship set.

A ship population analysis must trace both. The existence of `otherShipArr` does not prove it is the authoritative ship list; the global registry is separately exposed and has its own mutation API.

Previously confirmed native behavior:
- `ShipsManager.Add` rebuilds or updates the global array after checking for a matching entry.
- `ShipsManager.Remove` rebuilds the array without a matching entry.
- `ShipAI.CheckTarget` delegates nearest enemy-party target discovery to `ShipsManager`.
- `OpenWorldGenerator.Update` applies distance/timer gating before population-related branches.

## 3. Faction selection feeds the population model

The `Party` class provides:
- availability and classification (`IsAvailable`, `IsPirate`, `IsNation`, `IsPirateAlive`);
- random selection (`GetRandomParty`, `GetRandomEnemyParty`, `GetRandomPirateParty`);
- friend mapping and radar colors;
- player and network-player classification.

The native `SetFriend`/ `GetFriend` implementation confirms a symmetric friend mapping. `FindNearestShipEnemyParty` uses that mapping when filtering candidates. However, the exact random-selection weights and full availability policy are not yet reconstructed.

The `Pirates` class exposes five static float parameters (`pirate`, `smuggler`, `sailor`, `merchant`, `nobleMerchant`) and a state-dependent `GetPirateLocation(int)`. The names suggest categories but do not prove that the floats are probabilities or spawn weights. The next analysis must trace reads/writes of these fields and their consumers.

## 4. Jobs are operational world-state records

The `Job` class (TypeDefIndex 4029) stores:
- job type;
- primary and secondary area IDs;
- start area;
- price;
- cargo type;
- ship ID/reference index;
- party ID;
- previous job type.

The enum `eJob` defines 10 values: none, passenger, cargo, smuggle, escort, attackTown, cure, protectTown, captureShip and sideQuest.

The method surface separates generation from validation:

| Job type | Generation method | Validation method |
|---|---|---|
| Passenger | `GeneratePassenger` RVA `0x188F040` | `CheckPassenger` RVA `0x188F984` |
| Cure | `GenerateCure` RVA `0x188F2FC` | `CheckCure` RVA `0x188FC84` |
| Escort | `GenerateEscort` RVA `0x188F1B8` | `CheckEscort` RVA `0x188FEE0` |
| Cargo | `GenerateCargo` RVA `0x188F6B4` | `CheckCargo` RVA `0x1890348` |
| Attack town | `GenerateAttackTown` RVA `0x188F4F4` | `CheckAttackTown` RVA `0x1890110` |
| Protect town | `GenerateProtectTown` RVA `0x188F5BC` | `CheckProtectTown` RVA `0x189022C` |
| Smuggle | `GenerateSmuggle` RVA `0x188F144` | Included in general `Check`; dedicated check name not exposed |
| Capture ship | `GenerateCaptureShip` RVA `0x188F3FC` | `CheckCaptureShip` RVA `0x18905B4` |

This is a structured job system, not just a list of text prompts. The stored area/ship/party/cargo fields and paired generation/check methods indicate that jobs have world-state constraints and can become invalid. Exact checks, rewards and completion transitions require native reconstruction.

## 5. Job-to-mission bridge

The `Job` API additionally exposes:
- `ActivateSideQuest(area, area2)`;
- `Check()`, `Clear()`, `Has()`;
- `IsJobOnMission()`, `IsJobCaptureShip()`, `IsJobAttackTown()`;
- location and text generation methods.

`OpenWorldGenerator` separately exposes `JobEscort()` and `JobSideQuestEscort()` iterator factories. Earlier native work identified their MoveNext methods:
- `JobEscort.MoveNext` RVA `0x17D455C`;
- `JobSideQuestEscort.MoveNext` RVA `0x17D4C2C`.

This proves escort jobs have coroutine-driven runtime behavior in the world generator. It does not yet prove the exact activation/completion conditions or whether all job types are driven by the same mission manager.

## 6. Mission orchestration and world simulation

The previously inventoried `MissionManagerNew` and `SideQuestsManager` are separate from `Job`. Their coexistence with Job's operational fields suggests multiple mission layers:
- general generated jobs;
- side quests activated from areas;
- mission-specific classes and mission manager state.

The next step is to trace concrete calls from `Job.Check/ActivateSideQuest` and escort coroutine state machines into mission managers and location/ship APIs. Do not merge these layers conceptually until their call graph is confirmed.

## 7. Current integrated world loop

Evidence-backed high-level structure:

1. **World lifecycle:** `OpenWorld` activates the open-world layer; `OpenWorldGenerator.Generate/Update` initializes and advances world population.
2. **Spatial selection:** map/location helpers and free-point checks constrain where world entities can be placed.
3. **Faction choice:** `Party` exposes availability, friend and random-selection policies.
4. **Ship creation/registry:** world generation creates ships; `ShipsManager` maintains the global registry.
5. **Behavior:** individual `ShipAI` controllers select targets through `ShipsManager` and update movement/behavior.
6. **Objectives:** `Job` generates and validates location/ship/party/cargo-related tasks; escort coroutines execute at least one class of job at runtime.
7. **Mission layer:** `MissionManagerNew` and `SideQuestsManager` manage additional mission/side-quest state; exact links to each job type remain to be traced.

## 8. Next broad investigation pass

Rather than narrowing to a single method, the next pass should cover:

- `OpenWorldGenerator.Generate/OtherShip/CheckShips/CheckPlayerShips` call sites into `Party`, `ShipsManager` and ship spawning.
- Reads and writes of the five `Pirates` static float fields, and their effect on ship/party selection.
- Native bodies of all major `Job.Generate*` and `Job.Check*` methods as a grouped lifecycle.
- `SideQuestsManager` start/restart/availability methods and representative mission classes.
- `Map/Location` queries used by job and spawn validation.
- A direct-call dependency graph tying the above together.

## Limitations

- Metadata names/signatures prove API shape, not full semantics.
- Existing native evidence is reused only where documented in earlier stages.
- Probability, faction hostility and job completion rules are not inferred from names.
- IL2CPP does not preserve original C# comments or source-level local-variable names.
