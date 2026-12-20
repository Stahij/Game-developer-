# Geography, mission routing and side-quest lifecycle (stage 23)

## Scope and evidence standard

This stage covers Map, Location, Mission/MissionManagerNew and SideQuestsManager as one connected layer. Metadata comes from the supplied `dump.cs`; selected ARM64 routines were inspected in `libil2cpp.so`. Method inventories and fields are metadata facts. Native behavior is stated only for inspected bodies.

## 1. Map is both spatial registry and strategic interface

### State model

`Map` (TypeDefIndex 3630) owns:
- static `Location[] locations` and `Location[] treasureIslands`;
- static `activeLocation`, `hiddenTownsCount`, `maxTreasureIslandDistToTown` and `rememberTreasureIsland`;
- map scale (`mileMul`), map-part and particle prefabs;
- a current port-ship list and UI state for ship lists;
- independent-mission ship UID and busy state;
- per-port ship-list visibility dictionary.

This means the Map class combines a world-location registry with navigation/map presentation, port fleet browsing, town actions and independent-mission ship return/selection. It is not merely a renderer.

### Spatial and lifecycle API

Relevant methods include:
- `FillMap` RVA `0x1905380`;
- `InitLocations` RVA `0x190769C`;
- `GetLocation(int)` RVA `0x1900E78`;
- `GetDistanceInMiles(int,int)` RVA `0x190AACC`;
- `GetDistanceInMiles(Vector3,Vector3)` RVA `0x190AB44`;
- `StartOpenWorld`, `SetSail`, `AttackTown`, `SwitchToTown`;
- `PrepareShipsList`, `FillShipsList`, `ReturnShipFromIndependentMission`, `SelectTownAsNewBase`.

Previously inspected native control flow established that `FillMap` calls `InitLocations`. The two distance overloads distinguish location-ID distance from direct world-position distance. Their exact conversion and any route-cost modifiers require separate body-level analysis.

### Strategic map actions

The method surface exposes explicit actions for:
- sailing to a location;
- attacking a town;
- switching to town view;
- returning a ship from an independent mission;
- selecting a town as a new base;
- viewing ship lists associated with ports.

These are gameplay state transitions surfaced through Map. The class therefore sits at the junction of navigation, settlement interaction and fleet management.

## 2. Location is a stateful world entity

### Metadata fields

`Location` (TypeDefIndex 3589) stores:
- `lName`, private description;
- location type and owning party;
- location size and integer `area`;
- premium and hidden-town flags;
- minimum task requirement;
- original party and attached Mission;
- renderer/collider references;
- visibility and no-go flags.

The integer `area` is a key shared identifier: the native `Location.ChangeTownParty` implementation reads it and passes it to a task/state predicate before changing ownership.

### Ownership transition: native-confirmed

`Location.ChangeTownParty(eParty p)` — RVA `0x18EAC04`:
1. Ensures a global game-state singleton is initialized.
2. Reads the location's area field at object offset `+0x3C`.
3. Stores the requested party in the private original-party field at offset `+0x48`.
4. Reads a global game-state value and, when needed, invokes its initialization/accessor.
5. Calls a helper with the location area and a zero second argument.
6. Tests the helper's boolean result.
7. Writes either the requested party or zero into the current party field at offset `+0x34`.

This is a conditional ownership update, not an unconditional assignment. The original party is stored separately, and `RestoreOriginalParty` at `0x18EAC80` copies the saved original-party field back into the current party field. The exact semantics of the helper predicate are unresolved, so the condition should not be renamed as “quest complete” or “occupation allowed” without further evidence.

Other location methods expose `GetParty`, `GetExpensiveCargo`, `GetCheapCargo`, `In(area)`, `Pos()`, `GetName()`, visibility operations and `StartMission`. This is evidence that a location carries both spatial and economic/mission-facing behavior.

## 3. Mission records and mission orchestration

### Mission data structure

`Mission` stores:
- mission type;
- area;
- party;
- ship-ID array;
- two position vectors.

Its methods include:
- `ClearShips`;
- `In(area)`;
- `Generate(area,type)`;
- `GetDescription`;
- `PiratesReward`;
- `StartMission`;
- `StartSideQuestsWave(num)`;
- `OnOffsetPositions(offset)`;
- `SpawnMissionShips(waveNum)`;
- `GetSaveString` / `LoadFromString`.

The record is therefore not only a mission label: it holds area/faction/ship membership and spatial positions, supports spawning and wave startup, and has explicit serialization.

### MissionManagerNew

The class exposes five entry points:
- `Start` RVA `0x1915DFC`;
- `StartYielded` RVA `0x1915E1C`;
- `Rummors(int)` RVA `0x1915E9C`;
- `AddMission()` RVA `0x1915F98`.

Native reconstruction of `Rummors(int)` shows a dispatch table-like branch structure. It maps input values to a set of mission-type integers before calling a shared helper. Observed explicit mappings include input 0→8, 4→7, 5→12, 6→13, 7→14, and 8→18; other branches preserve or route values through the common helper. These are internal enum/integer values, not user-facing mission names. A separate global game-state field gates some branches.

Native `AddMission()`:
- reads a global state object and a current state field;
- checks whether a mission-related object/collection is present;
- queries state through a helper;
- chooses different integer mission arguments for the shared `Rummors` dispatcher;
- checks returned mission-type values and applies additional conditions before returning a boolean.

The body therefore performs state-dependent mission selection rather than simply appending a fixed mission. The exact meaning of the global state values and integer mission IDs must be mapped against the enum definition and downstream Mission.Generate call sites.

## 4. SideQuestsManager is a data-driven quest engine

### Data model

The class contains a large set of XML/project field identifiers. These include:
- mission type, required task, required quest, delay days;
- giver character and giver town;
- other-town recall;
- start/refused/briefing/intermediate/finished/failed dialogs;
- description and custom choice/action fields;
- rewards: gold, ship, blueprint, skill, ruby, treasure map, extra base, crew fill and set-player-base;
- target town, cargo type/amount, target ship/party/AI behavior/count;
- escorted ship/party/name and rescue ship/party/name;
- treasure difficulty.

Runtime state includes:
- loaded `Project`;
- `enabledQuests` and `enabledQuestsInMission`;
- current quest window item and window type;
- static solved-quest dictionary and replay-count dictionary;
- static active quest;
- quest replay limits and last quest UIDs;
- Portugal-related locks and a base-siege disable flag.

This is strong evidence of a content-driven quest system with structured prerequisites, dialog states, mission targets, rewards, replay policy and persistent completion state. It is not a hardcoded list of simple missions.

### Lifecycle surface

Key methods:
- initialization: `InitInstance`, `Awake`, `Start`, `StartYielded`, `Init`, `InitFromTestWWW`, `InitFromFiles`;
- persistence: `GetSaveString`, `LoadFromString`, `ClearAllMembers`;
- completion history: `SetSolvedQuest`, `IsSolvedQuest`, `IncreaseReplayedQuestsCount`, `GetReplayedQuestsCount`, `CanReplaySideQuests`;
- availability/UI: `GetEnabledQuests`, `GetNextQuest`, `OnClickSideQuest`, briefing/result/custom-choice callbacks;
- rewards: `GetQuestRewardText`, `AddQuestRewards`, `ExecuteFinishedCustomActions`;
- activation/outcomes: `GenerateActiveQuestArea`, `SolveActiveQuest`, `FailActiveQuest`, `RestartMission`;
- completion checks: sail to town, transport cargo, escort ship, attack town, wrong-area mission, find treasure.

### Quest completion checks

The separate methods `CheckFinished_SailToTown`, `CheckFinished_TransportCargoToTown`, `CheckFinished_EscortShip`, `CheckFinished_AttackTown`, `CheckFinishedOnMission_WrongArea` and `CheckFinished_FindTreasure` prove that quest completion is evaluated against multiple gameplay event categories. The exact condition in each check requires further native analysis; method names alone do not prove distance thresholds, cargo quantities or exact mission state.

The `FailActiveQuest` overloads accept `restartMission`, `showFailedDialog` and a failed-dialog ID, showing that failure handling can control both mission restart and presentation. `RestartMission` is coroutine-based.

## 5. End-to-end architecture established so far

The connected evidence supports this high-level flow:

1. `Map.FillMap/InitLocations` builds and initializes the location registry.
2. Each `Location` stores area, party, type, size, mission and access/visibility state.
3. Map actions can sail, attack a town, switch to town, choose a new base or return an independent-mission ship.
4. `Mission` stores area, party, ship IDs and positions; it can generate, spawn ships, start waves and serialize state.
5. `MissionManagerNew` performs state-dependent selection of mission-type integers.
6. `SideQuestsManager` loads structured quest content, filters enabled quests, tracks solved/replayed state, presents dialogs/choices, grants rewards and checks completion against world events.
7. `Location.ChangeTownParty` conditionally changes ownership and preserves an original-party value for restoration.

This is a connected architecture, but not yet a complete call graph: direct callers and data writes still need tracing between all these components.

## 6. Next broad pass

The next batch should cover the content/data boundary and actual quest conditions:

- inspect the `Project` / `ProjectItem` model and how XML/files are parsed into quest records;
- reconstruct enabled-quest filtering, prerequisites, delay days and replay restrictions;
- disassemble the completion checks for town travel, cargo delivery, escort, attack and treasure;
- map mission enum values to mission subclasses and `Mission.Generate` behavior;
- trace `Location.StartMission`, `Map.SetSail/AttackTown` and mission startup into scene transitions;
- identify which world events call the quest completion checks.

## Limitations

- The mission integer mappings above are native-observed internal values; their display names are not assigned without enum/call-site confirmation.
- Helper predicates and global game-state fields remain opaque where metadata symbols do not identify them.
- Side-quest field identifiers prove the supported data schema, not that every field is used by every quest.
- Original C# source, comments and local variable names are not recoverable from IL2CPP metadata alone.
