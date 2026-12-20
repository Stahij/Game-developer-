# Integrated faction, fleet, multiplayer and job systems (stage 21)

## Objective

Broaden the current investigation beyond individual faction methods. This pass connects faction policy, ship target selection, multiplayer fleet creation, location ownership and the job/mission layer. It uses the original IL2CPP metadata dump and selected native ARM64 bodies. It is an architecture-level expansion, not a claim that every subsystem has been fully decompiled.

## 1. Faction policy surface

The `Party` class exposes a complete policy-oriented API surface:

| Method | RVA | Responsibility indicated by signature |
|---|---:|---|
| `IsAvailable(eParty)` | `0x17D90F4` | Whether a party can be selected/used |
| `GetRandomParty()` | `0x17D935C` | Select a random party |
| `GetRandomEnemyParty()` | `0x17D94C0` | Select a random enemy party |
| `IsPirateAlive(eParty)` | `0x17D9578` | Check whether a pirate party remains active |
| `IsPirate(eParty)` | `0x17D9760` | Pirate classification |
| `IsNation(eParty)` | `0x17D9770` | Nation classification |
| `GetRandomPirateParty()` | `0x17D9780` | Select a pirate party |
| `PartyToFlagIndex(eParty,int)` | `0x17D8AB8` | Map party/type to flag index |

The `IsAvailable` native body is stateful: it reads global game-state data and branches on the requested party index. Several cases compare game-state/location identifiers against constants; others use alternate checks. It is therefore not a simple “party index is in range” test. The exact game-state meanings and full case-to-party mapping require resolving the global singleton and location identifiers.

The method body begins with a range split over party values and contains distinct branches for values 0–13. This confirms per-party or per-group availability logic. Do not infer that all pirate or nation IDs are treated uniformly without examining the remaining method and the helper predicates.

## 2. Ship target selection: a family, not a single nearest-enemy query

The `ShipsManager` metadata exposes several target selectors:

| Method | RVA | Input |
|---|---:|---|
| `FindShipToBoard(Ship)` | `0x1846B10` | Source ship |
| `FindShipToBoard(Ship,float)` | `0x1846B6C` | Source ship + range |
| `FindShipToFight(Ship)` | `0x1846DA8` | Source ship |
| `FindShipToAIFight(Ship)` | `0x184704C` | Source ship |
| `FindNearestShipInDirection(Ship,Vector3,Vector3)` | `0x1846880` | Source ship + position + direction |
| `FindFortTarget(Vector3,Vector3)` | `0x1846264` | Position + direction |
| `FindBaseFortTarget(Vector3,Vector3)` | `0x1846568` | Position + direction |

The native body of the ranged `FindShipToBoard` overload starts by obtaining the ship's position and validates its Unity object state. It loads the global ship registry and iterates the backing array. It squares the supplied range before comparing it with candidate distances, indicating a squared-distance threshold in the scan. It also obtains candidate position vectors and performs geometric tests. This is a spatial candidate search, not simply a faction lookup.

The method also invokes opaque helper routines before accepting candidates. Their semantics must be resolved before asserting that it selects only hostile, disabled, or otherwise boardable ships. The method's signature and name establish the purpose category; the precise eligibility policy is still under investigation.

The existence of separate `FindShipToFight` and `FindShipToAIFight` methods is important: player-facing fight selection and AI fight selection are distinct entry points and should not be assumed to share identical filters.

## 3. Multiplayer fleet layer

### Metadata-backed data model

`PartyShips` is a serializable wrapper around `Ship[] arr`.

`PlayerMulti` stores:
- `PartyShips[] partyShips`;
- `createdAnyAIShip`;
- `aiParty`;
- `startSecondEnemyPos`;
- pickup-position lists and free-index lists;
- pickup parent/ID/timer state;
- `finishPortAttackPos`.

The method surface includes:
- `StartMission`, `StepMission`;
- `GetAIShipsCountForPlayersCount(eMultiGameType,int)`;
- `CreateMultiplayerAIShips`;
- `CreateSecondWaveShips(int)`;
- `ReceiveCreateSecondWaveShip(int,Vector3,int)`;
- `CreateReefs`;
- racing and port-attack pickup creation/lookup methods.

This is a separate mission orchestration layer that creates and tracks AI ships and staged reinforcements. The `partyShips` arrays provide a party-indexed fleet representation in addition to the global `ShipsManager.ships` registry. Whether they are authoritative ownership lists or mission-local grouping caches must be determined by tracing writes and reads.

### Implications

The multiplayer layer is not just network synchronization: it includes AI fleet sizing, second-wave spawning and pickup placement. A complete world-AI model must distinguish:
1. global ship registry;
2. party-indexed ship arrays;
3. multiplayer mission-specific AI fleet state;
4. individual ShipAI behavior.

These layers may overlap but are not interchangeable.

## 4. Town ownership and world state

The native `TownsParty.UpdateParty(Location)` body iterates a static collection and checks candidate object types. It reads the location identifier from the supplied `Location` at offset `+0x3C`, compares it with an identifier returned from a helper on a candidate, and continues through configured entries.

This provides evidence of a location-keyed town-party update mechanism. It is a bridge between spatial world objects and faction ownership/state. The exact object type, update payload and trigger timing remain unresolved.

## 5. Jobs and mission-facing world logic

The `Job` metadata exposes a broad contract:
- persistent job state: type, area, second area, start area, price, cargo, ship, party;
- generation methods for passenger, cure, escort, cargo, attack-town, protect-town, smuggling and capture-ship jobs;
- validation/check methods for these job types;
- `ActivateSideQuest`, `Clear`, `Has`, `IsJobOnMission`;
- location and text generation methods.

This class is not merely a UI description object: it stores operational identifiers (area, ship, party, cargo) and provides separate validation methods. The next pass should trace which checks query `Map`, `Location`, `ShipsManager`, and mission managers. Until call sites are confirmed, those links remain expected integration points, not proven edges.

## 6. Integrated architecture model

The evidence now supports the following layered model:

- **Faction policy:** `Party` stores symmetric friend relations and exposes availability/classification/random-selection policies.
- **World ownership:** `TownsParty` maps location identifiers to town-party update candidates.
- **Global ship registry:** `ShipsManager` registers/removes ships and exposes enemy, party, white-flag/captured and target-selection queries.
- **Mission fleet orchestration:** `PlayerMulti` maintains party ship arrays and creates AI ships/reinforcement waves for multiplayer mission modes.
- **Individual ship behavior:** `ShipAI` periodically asks the manager for targets and executes behavior/state logic.
- **Mission/job layer:** `Job` creates and validates operational objectives involving locations, ships, cargo and parties.

This model distinguishes the global world registry from mission-local fleet grouping and from individual AI controllers.

## 7. Broad next pass

The next batch should cover several systems together:

1. **World generation and fleet creation:** trace `OpenWorldGenerator.OtherShip`, `CheckShips`, `CheckPlayerShips`, `ShipsManager.SpawnShip` and all calls into `Party.GetRandomParty/GetRandomEnemyParty`.
2. **Mission fleets:** reconstruct `PlayerMulti.GetAIShipsCountForPlayersCount`, `CreateMultiplayerAIShips`, `CreateSecondWaveShips`, and the reads/writes of `PartyShips.arr`.
3. **Combat/boarding:** compare `FindShipToBoard`, `FindShipToFight`, `FindShipToAIFight` and their opaque eligibility helpers.
4. **Jobs and locations:** map `Job.Generate/Check` methods to `Map`, `Location`, `ShipsManager` and mission state.
5. **Town/faction changes:** identify all writers of `TownsParty.TownsToChange` and the exact ownership mutation.

## Evidence and limitations

- Primary metadata: `/mnt/data/dumper_original/dump.cs`.
- Primary native binary: `/mnt/data/original_work/native/libil2cpp.so`.
- Native observations are limited to the listed method bodies and inspected ranges.
- Method names/signatures do not prove every implementation detail.
- Opaque runtime/helper calls remain unresolved.
- IL2CPP does not preserve original C# comments or source-level local variable names.
