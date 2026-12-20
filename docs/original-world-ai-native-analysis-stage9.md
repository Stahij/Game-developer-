# The Pirate: Caribbean Hunt — World AI and simulation, native analysis stage 9

## Scope and evidence

This stage moves beyond name-based indexing. It analyzes the original ARM64 `libil2cpp.so` together with the matching IL2CPP metadata and the generated class declarations.

- Original binary: ARM64 `libil2cpp.so` from the 10.3.1 package.
- Metadata: IL2CPP metadata v39, parsed by Il2CppDumper-Pro.
- Native disassembly: **162 game methods** across `OpenWorld`, `OpenWorldGenerator`, `Map`, `Weather`, `ShipAI`, `ShipsManager`, and `MissionManagerNew`.
- The full disassembly was generated locally as `world_ai_native_stage9.asm` (1,102,009 bytes; 22,252 lines). This source artifact is retained in the analysis workspace; this repository report records the findings and selected RVAs.

RVA means the image-relative address reported by IL2CPP metadata, not an on-disk file offset. Decompiled declarations contain empty method bodies; behavioral claims below are based on native instructions and previously validated method-level analysis.

## 1. World controller and generated world state

### OpenWorld

| Method | RVA | Recovered role |
|---|---:|---|
| PositionFromLocation(int) | 0x17B1134 | Converts a location/area identifier to a world-map coordinate. |
| Initialize() | 0x17B118C | Initializes the open-world runtime object. |
| Active() | 0x17B1350 | Reports whether the open-world instance is active. |

The global controller is deliberately small: the persistent world-generation and population logic lives in `OpenWorldGenerator`, while the location/map model is exposed through `Map`.

### OpenWorldGenerator fields recovered from IL2CPP declarations

| Field | Offset | Meaning supported by field name/type |
|---|---:|---|
| shoreGeneratorPrefab | 0x20 | Shore generator prefab |
| startPlayer | 0x28 | Starting player transform |
| shore | 0x30 | Generated shore object |
| shoreScenePos | 0x38 | Shore scene position |
| shoreSize / mapSize | 0x44 / 0x48 | Shore and world-map dimensions |
| checkShipTime | 0x4C | Ship-check timer |
| prevTreasureIslandId | 0x50 | Previous treasure-island identifier |
| reef | 0x58 | Reef object array |
| startScriptTime | 0x60 | Start timestamp |
| lastIslandLoc / lastTreasureIslandLoc / lastTownLoc | 0x68 / 0x6C / 0x70 | Last generated location identifiers |
| floatingCrate | 0x78 | Floating crate object |
| gTime / suTime / sTime | 0x80 / 0x90 / 0x94 | Timers (exact semantics not established) |
| survivor | 0x88 | Survivor object |
| otherShipArr | 0x98 | World ship array |
| town / hiddenTown | 0xA0 / 0xA8 | Town objects |
| island / treasureIsland / prevTreasureIsland | 0xB0 / 0xB8 / 0xC0 | Island objects |
| wreck / wreckPrefab | 0xC8 / 0xD0 | Wreck instance and prefab array |
| ship / escortedShips / escortedParty | 0xD8 / 0xE0 / 0xE8 | Current ship and escort-job state |

Static state includes the singleton instance, world-map scale factors, layer mask, treasure-island tracking, survivor/town/island prefabs, and ghost-ship/whaler counters.

### World-generation entry points

| Method | RVA |
|---|---:|
| Awake | 0x17B13D0 |
| Generate | 0x17B17E4 |
| OnEnable | 0x17B2058 |
| GenerateTown | 0x17B20DC |
| GenerateIslandLocation | 0x17B2818 |
| GenerateTreasureIsland | 0x17B2CEC |
| GetPlayerMapOffset | 0x17B3544 |
| Update | 0x17B3654 |
| GenerateWreck | 0x17B4350 |
| OtherShip | 0x17B45FC |
| GenerateReef | 0x17B4FE0 |
| CheckShips | 0x17B5580 |
| CheckPlayerShips | 0x17B5858 |
| GetRandomPointAround | 0x17B5C24 |
| IsPointOnIsland | 0x17B5D90 |
| TryCreateAtAngle | 0x17B5F5C |
| CreateWreck | 0x17B6240 |

### Confirmed native behavior in Generate

The native body at `0x17B17E4` is not a trivial wrapper. It performs one-time class/static initialization, accesses global game-state objects, and copies world-generation configuration/state into the generator instance. The method then continues through a larger sequence of setup and generation work; the method body is substantially longer than a simple prefab-instantiation call.

The initialization sequence is guarded by a static byte flag. The code resolves a series of static Unity/game objects and calls their class initializers before continuing. It reads game-state members through global singleton references and stores world-related values into the current generator object. This establishes that generation is coordinated with the existing game state rather than being an isolated random map routine.

**Not claimed:** exact spawn probabilities or all generated-object ordering. Those require full reconstruction of every branch and the referenced helper methods.

### Placement helpers

- `GetFreeRandomPointAround` (0x17B1C24) is a static search helper taking a center position, maximum search radius and sphere radius.
- `GetRandomPointAround` (0x17B5C24) is an instance helper for a random point around a position.
- `IsPointOnIsland` (0x17B5D90) is the island/land predicate.
- `TryCreateAtAngle` (0x17B5F5C) is an angle-constrained placement attempt.
- `GenerateReef`, `GenerateTown`, `GenerateIslandLocation`, `GenerateTreasureIsland`, and `GenerateWreck` are separate generation paths, not one generic placement method.

## 2. World ship population

### CheckShips

Native body: `0x17B5580`.

Confirmed from the disassembly:

1. The method reads the generator's `otherShipArr` field at offset `0x98`.
2. It iterates the array by index, loading each ship reference.
3. It performs Unity object validity/null checks before accessing ship components and transforms.
4. It obtains world-space position data and performs additional tests against world/game state.
5. It contains conditional branches that skip or process individual entries; this is a maintenance/validation loop, not a simple count.

The native body has a bounded loop over the array and multiple Unity component/transform calls. The exact destruction/replacement policy for every branch is not asserted here.

### CheckPlayerShips

Native body: `0x17B5858`.

The method has its own separate implementation and static initialization path. It reads game state and ship/player-related objects and performs guarded processing. It must not be conflated with `CheckShips`: the original code deliberately separates world ship-array maintenance from player-ship checks.

### OtherShip

RVA `0x17B45FC`. This is a per-index world-ship processing entry point, distinct from the maintenance loops. The generator also tracks special world entities through static counters named `ghostShipCounter` and `whalerCounter`; the field names are preserved from metadata, while their exact increment/reset rules remain to be reconstructed.

## 3. ShipAI state machine

### Object layout

| Field | Offset |
|---|---:|
| target | 0x20 |
| ship | 0x28 |
| type (`eAI`) | 0x30 |
| ready | 0x34 |
| followAndAvoid | 0x44 |
| targetAvoid | 0x48 |
| avoidFort | 0x50 |
| startPoint | 0x68 |
| attackDistance | 0x70 |
| backToStartPoint | 0x74 |
| abordageFight | 0x75 |

Static `holdFire` and layer masks control shared firing/collision filtering.

### Native entry points

| Method | RVA |
|---|---:|
| Awake | 0x18060CC |
| Start | 0x1806168 |
| SetBehaviour | 0x18062C4 |
| CheckEscape | 0x1806404 |
| BehaviourFollowAndAvoid | 0x1806470 |
| CheckCollision | 0x180647C |
| CastFire | 0x1806510 |
| CheckDistanceFromStartPoint | 0x1806A64 |
| CheckTarget | 0x1806AF8 |
| StartFight / EndFight | 0x1806BB4 / 0x1806BC0 |
| IsOnDuty | 0x1806BC8 |
| Update | 0x1806D18 |
| SailBackToStartPoint | 0x1808140 |
| Fire | 0x1808418 |
| PlayerAIChooseAmmo | 0x18085B0 |

### SetBehaviour transitions

Previously validated native analysis shows:

- Behavior value **3** forces the attached ship's mode to **2** when the ship is not already in that mode, then stores AI type **1**.
- Behavior value **6** starts the `CheckEscape` coroutine and normalizes the stored type to **0**.
- Other enum values must not be assigned descriptive labels until the `eAI` enum declaration is recovered and matched to the switch/branch logic.

### Target acquisition

`CheckTarget` is a coroutine state machine. Its `MoveNext` implementation was previously analyzed at RVA `0x1808FC8`.

- AI type **5** uses a special target path.
- Other types query `ShipsManager.FindNearestShipEnemyParty`.
- The coroutine waits for a randomized interval of **2–5 seconds** before another target scan.
- Target selection is therefore periodic, not necessarily performed every frame.

### Fight and navigation behavior

- `StartFight` and `EndFight` are separate fight lifecycle methods.
- `IsOnDuty` is a separate duty-state predicate.
- `CheckDistanceFromStartPoint` is a coroutine, indicating return-distance monitoring can yield over time.
- `SailBackToStartPoint` is the explicit return-navigation method.
- `CastFire` performs a physics-based line-of-fire check; `Fire` delegates into the ship's firing path.

## 4. ShipsManager: global ship registry and tactical queries

The manager exposes a central static registry and multiple tactical query functions. It is not merely a list wrapper.

### Registry lifecycle

| Method | RVA |
|---|---:|
| Awake / Start | 0x1843960 / 0x1843A1C |
| SpawnShip | 0x1843B14 |
| Add / Remove | 0x1843CA8 / 0x1843F64 |
| GetAllShips | 0x18440CC |
| GetAllShipsOfParty | 0x1844144 |
| GetAllNonNetPlayerShips | 0x1844384 |

### Tactical and world queries

| Method | RVA |
|---|---:|
| GetNumberShipsOfPartyRange | 0x184461C |
| FindNearestShipEnemyParty | 0x184474C |
| FindNearestShip | 0x1844A34 |
| GetWhiteFlagShipInDist | 0x1844E08 |
| IsEnemyShip (overloads) | 0x1844FBC / 0x1845138 |
| CountEnemyShips (overloads) | 0x184532C / 0x1845524 |
| IsAliveEnemyWhiteFlagShip | 0x18456A4 |
| CountAliveEnemyWhiteFlagOrCapturedShips | 0x184587C |
| IsEnemyShipInArea | 0x1845A68 |
| RemovePartyShips | 0x1845BC8 |
| GetNumberOfPartyShips | 0x1845E28 |
| FindFortTarget / FindBaseFortTarget | 0x1846264 / 0x1846568 |
| FindNearestShipInDirection | 0x1846880 |
| FindShipToBoard (overloads) | 0x1846B10 / 0x1846B6C |
| FindShipToFight | 0x1846DA8 |
| FindShipToAIFight | 0x184704C |

Previously validated native behavior:

- `FindNearestShipEnemyParty` iterates the registered ship collection, excludes invalid/ineligible candidates, checks party/enemy relationship and ship state, and compares spatial distances.
- `FindShipToAIFight` does not simply return the nearest ship. It checks candidate validity, party exclusions (including party 14), liveness, world positions, forward vectors and ship-size constraints.
- Boarding, ordinary fight and AI-fight selection are separate functions with separate entry points.

The manager also owns multiplayer barrel and cargo-pickup lookup/registration methods. These are adjacent world-object registries, not evidence that barrels or cargo pickups are ship AI.

## 5. Map and location model

### Map lifecycle and world handoff

| Method | RVA |
|---|---:|
| Start / Update | 0x1904964 / 0x19049A0 |
| OnEnable | 0x19050C0 |
| FillMap | 0x1905380 |
| InitLocations | 0x190769C |
| StartOpenWorld | 0x1909F50 |
| SetSail | 0x1909FFC |
| AttackTown | 0x190A02C |
| SwitchToTown | 0x190A05C |
| StartMulti / OnLoadingMultiplayerLevel | 0x190A564 / 0x190A600 |
| BackFromMulti | 0x190A64C |

### Location and distance methods

- `GetLocation(int)` at `0x1900E78` resolves an area/location identifier.
- `GetLocationPos` overloads at `0x190A8C8` and `0x190A920` expose world/map position.
- `GetDistanceInMiles(int,int)` at `0x190AACC` resolves both identifiers through `GetLocation`, then tail-branches to the Location-object overload.
- `GetDistanceInMiles(Location,Location)` at `0x190AB44` checks Unity object validity for both locations before proceeding into the distance calculation path.
- Float-returning variants exist at `0x190AD0C` and `0x190AEBC`.

The ID overload therefore does not duplicate the distance calculation; it resolves the location objects and delegates to the object overload.

### Mission and job location selection

The map class contains distinct selectors for:
- free mission locations around a center;
- mission locations around a point;
- job towns;
- attack-town jobs;
- protect-town jobs;
- free locations between two endpoints;
- random/closest treasure islands;
- treasure-island ID lookup and validation.

These functions show that mission placement is integrated with the world location model, not only selected by quest scripts.

## 6. Weather simulation

### Fields

| Field | Type |
|---|---|
| windDir | Vector3 |
| sunDir | Vector3 |
| sunColor | Color |
| windAngle | float |
| windStrength | float |
| storm / rain / dark | bool |
| colorSetupMaterial | enum |
| instance | Weather singleton |
| change | float instance field |

### Entry points

| Method | RVA |
|---|---:|
| SetStorm | 0x1885A7C |
| Awake | 0x1885B10 |
| Start | 0x1885CC8 |
| StartYielded | 0x1885CE8 |
| SetWindDirection | 0x1885D7C |
| ChangeWind | 0x1885EAC |
| OnMultiplayerChangeWeatherWind | 0x1885F40 |
| Update | 0x1886010 |

### Confirmed Update behavior

The native `Weather.Update` body at `0x1886010` reads an instance float at offset `0x20` and adjusts it using a time-dependent value. It reads a boolean at a global game-state offset and uses a **3× multiplier** in one branch of the change calculation. It clamps the resulting value at zero and then updates the weather-related state/transform path.

This confirms that weather has a time-evolving local parameter and a branch affected by a global game-state boolean. The exact semantic label of the boolean and the physical interpretation of the float are not established by this method alone.

`SetWindDirection` updates wind-direction state and related derived values. `ChangeWind` is a coroutine, so wind changes are scheduled over time. `OnMultiplayerChangeWeatherWind` is the explicit multiplayer synchronization entry point.

## 7. Reconstructed subsystem relationship map

```text
OpenWorld.Initialize
  └─ OpenWorldGenerator lifecycle
      ├─ Generate
      │   ├─ GenerateTown
      │   ├─ GenerateIslandLocation
      │   ├─ GenerateTreasureIsland
      │   ├─ GenerateWreck / CreateWreck
      │   └─ GenerateReef
      ├─ placement helpers
      │   ├─ GetFreeRandomPointAround
      │   ├─ GetRandomPointAround
      │   ├─ IsPointOnIsland
      │   └─ TryCreateAtAngle
      └─ world population
          ├─ CheckShips
          ├─ CheckPlayerShips
          └─ OtherShip(index)

Map
  ├─ InitLocations / FillMap
  ├─ GetLocation / GetLocationPos / GetDistanceInMiles
  ├─ mission/job location selectors
  └─ StartOpenWorld / SetSail / AttackTown / SwitchToTown

ShipsManager
  ├─ global ship registry
  ├─ party/enemy filtering
  ├─ nearest/directional/fort target queries
  └─ boarding/fight/AI-fight selection
       └─ ShipAI
           ├─ SetBehaviour
           ├─ CheckTarget coroutine
           ├─ CheckDistanceFromStartPoint coroutine
           ├─ CheckEscape coroutine
           ├─ CastFire
           └─ Fire

Weather
  ├─ SetStorm
  ├─ SetWindDirection
  ├─ ChangeWind coroutine
  └─ multiplayer weather/wind synchronization
```

The diagram is a subsystem map. Only relationships explicitly described above are asserted; it is not a complete direct-call graph.

## 8. Completion status for this direction

### Recovered in this stage

- Native disassembly generated for 162 methods in the central world/AI/map/weather/mission-manager class set.
- OpenWorldGenerator field layout and generation entry-point inventory.
- Native structural evidence for Generate, CheckShips, CheckPlayerShips, Map distance delegation and Weather.Update.
- ShipAI state layout and known behavior transitions, target-scan cadence and navigation/fight entry points.
- ShipsManager registry and tactical query surface, with previously validated nearest-enemy and AI-fight filtering behavior.
- Map location/distance and mission-location selection API.

### Still unresolved

- Exact numerical spawn rates, generation weights and all random distributions.
- Complete field semantics for every OpenWorldGenerator timer and world-state variable.
- Full reconstruction of every branch in all 162 native methods into readable C#.
- Full enum mapping for `eAI` and all ship-party relation values.
- Exact weather parameter units, global multiplier meaning and all environmental effects.
- A verified complete direct-call graph including indirect calls and Unity callbacks.

**Conclusion:** the direction is now substantially reconstructed at metadata, layout and native-control-flow level, but it is not honestly describable as a complete original C# source recovery. Remaining work is concrete and bounded: finish branch-by-branch pseudocode for the world generator, ShipAI coroutine state machines, ship query algorithms and weather transitions before marking the subsystem complete.
