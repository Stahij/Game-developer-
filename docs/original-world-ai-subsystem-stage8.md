# The Pirate: Caribbean Hunt — subsystem 01: World AI and world simulation

> Evidence source: IL2CPP metadata dump (`ScriptMethod`) from the original ARM64 build. 
> RVAs are image-relative method addresses from the matching `libil2cpp.so`; they are not file offsets.

## Scope and completeness

- Metadata records scanned: **144,000**.
- Game-specific classes inventoried below: **24**.
- Every metadata method record assigned to each listed class is included in the per-class tables.
- Class selection is a semantic subsystem boundary, not a keyword count. Generic engine, SDK and compiler-generated infrastructure is excluded unless it belongs to a listed game class.
- This is a complete metadata/API inventory for the selected class set, not a claim that original C# source has been recovered. IL2CPP metadata does not preserve original comments, local variable names or exact source layout.

## System decomposition

1. **World bootstrap and lifecycle** — `OpenWorld.Initialize`, `OpenWorldGenerator.Awake/OnEnable/Generate/Update`.
2. **World placement and procedural content** — free-point search, reef placement, island/town/treasure-island/wreck generation, angle-based placement and island tests.
3. **World map and spatial queries** — location registry, coordinate conversion, distance-in-miles, nearest-location selection, mission-location selection and treasure-island pairing.
4. **Locations and settlement simulation** — base/island/town-island generation, town ownership/party updates, multiplayer location ownership and presentation.
5. **Ambient and faction simulation** — weather/wind, pirate/faction state, jobs and side-quest orchestration.
6. **Ship population and autonomous behavior** — world ship checks, player fleet checks, ship registry, enemy selection, combat target selection and individual `ShipAI` state machine.
7. **Mission orchestration** — mission manager, rumors, side quests and mission UI/world hand-off.

## Key control flow reconstructed from method names and signatures

```text
OpenWorld.Initialize / OpenWorld.Active
  -> OpenWorldGenerator.Awake -> Generate -> Update
       -> GenerateTown / GenerateIslandLocation / GenerateTreasureIsland / GenerateWreck / GenerateReef
       -> GetFreeRandomPointAround / GetRandomPointAround / IsPointOnIsland / TryCreateAtAngle
       -> CheckShips / CheckPlayerShips / OtherShip / JobEscort / JobSideQuestEscort
  -> Map.InitLocations / FillMap / GetLocation / GetLocationPos / GetDistanceInMiles*
       -> GetFreeMissionLocationAround / GetMissionLocationAround / GetJobTown / GetJobAttackTown / GetJobProtectTown
       -> SelectRandomTreasureIsland / SelectClosestTreasureIsland / IsValidTreasureIsland
  -> Location generators + TownGenerator + IslandGenerator + TownsParty
  -> Weather.ChangeWind
  -> ShipsManager registry + FindNearestShipEnemyParty / FindShipToFight / FindShipToAIFight
       -> ShipAI.SetBehaviour / CheckTarget / CheckDistanceFromStartPoint / Update / Fire
  -> MissionManagerNew + SideQuestsManager + Mission_* state machines
```

The arrows above describe a supported subsystem relationship, not proof of a direct call at every arrow. The exact call graph must be confirmed from native call instructions and runtime data.

## Full method inventory by class

### `OpenWorldGenerator` — 23 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x17b13d0` | `Awake` | `void OpenWorldGenerator__Awake (OpenWorldGenerator_o* __this, const MethodInfo* method);` |
| `0x17b17e4` | `Generate` | `void OpenWorldGenerator__Generate (OpenWorldGenerator_o* __this, const MethodInfo* method);` |
| `0x17b1c24` | `GetFreeRandomPointAround` | `UnityEngine_Vector3_o OpenWorldGenerator__GetFreeRandomPointAround (UnityEngine_Vector3_o pos, float maxSearchRadius, float sphereRadius, const MethodInfo* method);` |
| `0x17b1f30` | `JobEscort` | `System_Collections_IEnumerator_o* OpenWorldGenerator__JobEscort (OpenWorldGenerator_o* __this, const MethodInfo* method);` |
| `0x17b1f88` | `JobSideQuestEscort` | `System_Collections_IEnumerator_o* OpenWorldGenerator__JobSideQuestEscort (OpenWorldGenerator_o* __this, const MethodInfo* method);` |
| `0x17b1ffc` | `SetPrevTreasureIslandId` | `void OpenWorldGenerator__SetPrevTreasureIslandId (int32_t id, const MethodInfo* method);` |
| `0x17b2058` | `OnEnable` | `void OpenWorldGenerator__OnEnable (OpenWorldGenerator_o* __this, const MethodInfo* method);` |
| `0x17b20dc` | `GenerateTown` | `void OpenWorldGenerator__GenerateTown (OpenWorldGenerator_o* __this, const MethodInfo* method);` |
| `0x17b2818` | `GenerateIslandLocation` | `void OpenWorldGenerator__GenerateIslandLocation (OpenWorldGenerator_o* __this, const MethodInfo* method);` |
| `0x17b2cec` | `GenerateTreasureIsland` | `void OpenWorldGenerator__GenerateTreasureIsland (OpenWorldGenerator_o* __this, const MethodInfo* method);` |
| `0x17b3544` | `GetPlayerMapOffset` | `UnityEngine_Vector3_o OpenWorldGenerator__GetPlayerMapOffset (const MethodInfo* method);` |
| `0x17b3654` | `Update` | `void OpenWorldGenerator__Update (OpenWorldGenerator_o* __this, const MethodInfo* method);` |
| `0x17b4350` | `GenerateWreck` | `void OpenWorldGenerator__GenerateWreck (OpenWorldGenerator_o* __this, const MethodInfo* method);` |
| `0x17b45fc` | `OtherShip` | `void OpenWorldGenerator__OtherShip (OpenWorldGenerator_o* __this, int32_t index, const MethodInfo* method);` |
| `0x17b4fe0` | `GenerateReef` | `void OpenWorldGenerator__GenerateReef (OpenWorldGenerator_o* __this, const MethodInfo* method);` |
| `0x17b5580` | `CheckShips` | `void OpenWorldGenerator__CheckShips (OpenWorldGenerator_o* __this, const MethodInfo* method);` |
| `0x17b5858` | `CheckPlayerShips` | `void OpenWorldGenerator__CheckPlayerShips (OpenWorldGenerator_o* __this, const MethodInfo* method);` |
| `0x17b5c24` | `GetRandomPointAround` | `UnityEngine_Vector3_o OpenWorldGenerator__GetRandomPointAround (OpenWorldGenerator_o* __this, UnityEngine_Vector3_o pos, float radius, const MethodInfo* method);` |
| `0x17b5d90` | `IsPointOnIsland` | `bool OpenWorldGenerator__IsPointOnIsland (UnityEngine_Vector3_o pos, const MethodInfo* method);` |
| `0x17b5f5c` | `TryCreateAtAngle` | `bool OpenWorldGenerator__TryCreateAtAngle (OpenWorldGenerator_o* __this, float angle2, const MethodInfo* method);` |
| `0x17b6240` | `CreateWreck` | `void OpenWorldGenerator__CreateWreck (OpenWorldGenerator_o* __this, UnityEngine_Vector3_o pos, const MethodInfo* method);` |
| `0x17b6484` | `.ctor` | `void OpenWorldGenerator___ctor (OpenWorldGenerator_o* __this, const MethodInfo* method);` |
| `0x17b64a4` | `.cctor` | `void OpenWorldGenerator___cctor (const MethodInfo* method);` |

### `OpenWorld` — 4 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x17b1134` | `PositionFromLocation` | `UnityEngine_Vector2_o OpenWorld__PositionFromLocation (int32_t area, const MethodInfo* method);` |
| `0x17b118c` | `Initialize` | `void OpenWorld__Initialize (const MethodInfo* method);` |
| `0x17b1350` | `Active` | `bool OpenWorld__Active (const MethodInfo* method);` |
| `0x17b13c8` | `.ctor` | `void OpenWorld___ctor (OpenWorld_o* __this, const MethodInfo* method);` |

### `Map` — 67 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x1900e78` | `GetLocation` | `Location_o* Map__GetLocation (int32_t area, const MethodInfo* method);` |
| `0x1904964` | `Start` | `void Map__Start (Map_o* __this, const MethodInfo* method);` |
| `0x19049a0` | `Update` | `void Map__Update (Map_o* __this, const MethodInfo* method);` |
| `0x19049a4` | `StepScrollShipsList` | `void Map__StepScrollShipsList (Map_o* __this, const MethodInfo* method);` |
| `0x1904fb8` | `OnDestroy` | `void Map__OnDestroy (Map_o* __this, const MethodInfo* method);` |
| `0x19050c0` | `OnEnable` | `void Map__OnEnable (Map_o* __this, const MethodInfo* method);` |
| `0x1905300` | `ShowDescriptionWindow` | `void Map__ShowDescriptionWindow (Map_o* __this, bool show, const MethodInfo* method);` |
| `0x1905380` | `FillMap` | `void Map__FillMap (Map_o* __this, const MethodInfo* method);` |
| `0x190769c` | `InitLocations` | `void Map__InitLocations (const MethodInfo* method);` |
| `0x1907eb4` | `ScrollInit` | `System_Collections_IEnumerator_o* Map__ScrollInit (Map_o* __this, Location_o* l, Location_o* l2, const MethodInfo* method);` |
| `0x1907f50` | `CenterOnLocationAfterOpen2` | `System_Collections_IEnumerator_o* Map__CenterOnLocationAfterOpen2 (Map_o* __this, Location_o* l, const MethodInfo* method);` |
| `0x1907fd8` | `FillShipsList` | `void Map__FillShipsList (Map_o* __this, const MethodInfo* method);` |
| `0x1909460` | `GetScrollScale` | `float Map__GetScrollScale (const MethodInfo* method);` |
| `0x19094d8` | `FindNearestLocationToPlayerPosition` | `Location_o* Map__FindNearestLocationToPlayerPosition (float rangeInMiles, const MethodInfo* method);` |
| `0x1909820` | `FindNearestAvailableTownOrBaseToPlayerPosition` | `Location_o* Map__FindNearestAvailableTownOrBaseToPlayerPosition (const MethodInfo* method);` |
| `0x1909ba0` | `CenterOnLocationAfterOpen` | `void Map__CenterOnLocationAfterOpen (Location_o* l, bool showParticle, const MethodInfo* method);` |
| `0x1909c98` | `CenterOnLocation` | `void Map__CenterOnLocation (Map_o* __this, Location_o* l, const MethodInfo* method);` |
| `0x1909d54` | `OnDisable` | `void Map__OnDisable (Map_o* __this, const MethodInfo* method);` |
| `0x1909f50` | `StartOpenWorld` | `void Map__StartOpenWorld (Map_o* __this, const MethodInfo* method);` |
| `0x1909f80` | `LoadSceneSeaFade` | `System_Collections_IEnumerator_o* Map__LoadSceneSeaFade (Map_o* __this, int32_t type, const MethodInfo* method);` |
| `0x1909ffc` | `SetSail` | `void Map__SetSail (Map_o* __this, const MethodInfo* method);` |
| `0x190a02c` | `AttackTown` | `void Map__AttackTown (Map_o* __this, const MethodInfo* method);` |
| `0x190a05c` | `SwitchToTown` | `void Map__SwitchToTown (Map_o* __this, const MethodInfo* method);` |
| `0x190a08c` | `IsBusy` | `bool Map__IsBusy (Map_o* __this, const MethodInfo* method);` |
| `0x190a0bc` | `KeepLocationsForMultiSessionShop` | `void Map__KeepLocationsForMultiSessionShop (Map_o* __this, const MethodInfo* method);` |
| `0x190a338` | `DestroyLocationsKeptForMultiplayerShop` | `void Map__DestroyLocationsKeptForMultiplayerShop (const MethodInfo* method);` |
| `0x190a564` | `StartMulti` | `void Map__StartMulti (const MethodInfo* method);` |
| `0x190a600` | `OnLoadingMultiplayerLevel` | `void Map__OnLoadingMultiplayerLevel (const MethodInfo* method);` |
| `0x190a64c` | `BackFromMulti` | `void Map__BackFromMulti (int32_t result, const MethodInfo* method);` |
| `0x190a730` | `UpdateAfterAddedExtraBaseReward` | `void Map__UpdateAfterAddedExtraBaseReward (const MethodInfo* method);` |
| `0x190a77c` | `GetLocationName` | `System_String_o* Map__GetLocationName (int32_t area, const MethodInfo* method);` |
| `0x190a8c8` | `GetLocationPos` | `UnityEngine_Vector3_o Map__GetLocationPos (int32_t a1, const MethodInfo* method);` |
| `0x190a920` | `GetLocationPos` | `UnityEngine_Vector3_o Map__GetLocationPos (Location_o* loc1, const MethodInfo* method);` |
| `0x190aacc` | `GetDistanceInMiles` | `int32_t Map__GetDistanceInMiles (int32_t a1, int32_t a2, const MethodInfo* method);` |
| `0x190ab44` | `GetDistanceInMiles` | `int32_t Map__GetDistanceInMiles (Location_o* loc1, Location_o* loc2, const MethodInfo* method);` |
| `0x190ad0c` | `GetDistanceInMilesFlt` | `float Map__GetDistanceInMilesFlt (Location_o* loc1, Location_o* loc2, const MethodInfo* method);` |
| `0x190aebc` | `GetDistanceInMilesFlt` | `float Map__GetDistanceInMilesFlt (Location_o* loc1, UnityEngine_Vector3_o pos2, const MethodInfo* method);` |
| `0x190b028` | `GetFreeMissionLocationAround` | `System_Int32_array* Map__GetFreeMissionLocationAround (int32_t area, int32_t dist, const MethodInfo* method);` |
| `0x190b244` | `GetMissionLocationAround` | `System_Int32_array* Map__GetMissionLocationAround (int32_t area, int32_t dist, const MethodInfo* method);` |
| `0x190b428` | `GetJobTown` | `int32_t Map__GetJobTown (int32_t area, const MethodInfo* method);` |
| `0x190b7a0` | `GetJobAttackTown` | `int32_t Map__GetJobAttackTown (int32_t area, const MethodInfo* method);` |
| `0x190ba24` | `GetJobProtectTown` | `int32_t Map__GetJobProtectTown (int32_t area, const MethodInfo* method);` |
| `0x190bc6c` | `GetFreeMissionLocationBetween` | `System_Int32_array* Map__GetFreeMissionLocationBetween (int32_t area1, int32_t area2, const MethodInfo* method);` |
| `0x190bcd4` | `GetFreeMissionLocationBetween` | `System_Int32_array* Map__GetFreeMissionLocationBetween (int32_t area1, int32_t area2, int32_t exclude, const MethodInfo* method);` |
| `0x190c254` | `UpdateDescription` | `void Map__UpdateDescription (Map_o* __this, const MethodInfo* method);` |
| `0x190c2b8` | `PrintFreeTowns` | `void Map__PrintFreeTowns (Map_o* __this, const MethodInfo* method);` |
| `0x190c510` | `RememberRandomTreasureIslandBeforeEnterIsland` | `void Map__RememberRandomTreasureIslandBeforeEnterIsland (const MethodInfo* method);` |
| `0x190c574` | `SelectRandomTreasureIsland` | `PairTownTreasureIsland_o* Map__SelectRandomTreasureIsland (const MethodInfo* method);` |
| `0x190c5c4` | `SelectRandomTreasureIsland` | `PairTownTreasureIsland_o* Map__SelectRandomTreasureIsland (int32_t nearTown, const MethodInfo* method);` |
| `0x190cb38` | `SelectClosestTreasureIsland` | `PairTownTreasureIsland_o* Map__SelectClosestTreasureIsland (int32_t nearTown, const MethodInfo* method);` |
| `0x190ccfc` | `GetPlayerDistanceInMilesToTreasureIsland` | `float Map__GetPlayerDistanceInMilesToTreasureIsland (int32_t tiId, const MethodInfo* method);` |
| `0x190d020` | `FindTreasureIslandById` | `Location_o* Map__FindTreasureIslandById (int32_t islandId, const MethodInfo* method);` |
| `0x190d0cc` | `IsValidTreasureIsland` | `bool Map__IsValidTreasureIsland (int32_t islandId, int32_t townId, const MethodInfo* method);` |
| `0x190d1d8` | `PrepareShipsList` | `void Map__PrepareShipsList (Map_o* __this, const MethodInfo* method);` |
| `0x190d748` | `OnClickSwitchShowShipsList` | `void Map__OnClickSwitchShowShipsList (Map_o* __this, const MethodInfo* method);` |
| `0x190d7b0` | `OnClickShipsListPrev` | `void Map__OnClickShipsListPrev (Map_o* __this, const MethodInfo* method);` |
| `0x190d7c8` | `OnClickShipsListNext` | `void Map__OnClickShipsListNext (Map_o* __this, const MethodInfo* method);` |
| `0x190d808` | `OnClickShipsListSwitchShowPortShips` | `void Map__OnClickShipsListSwitchShowPortShips (Map_o* __this, int32_t idx, const MethodInfo* method);` |
| `0x190da68` | `OnClickShipsListPort` | `void Map__OnClickShipsListPort (Map_o* __this, int32_t idx, const MethodInfo* method);` |
| `0x190da6c` | `OnClickShipsListShip` | `void Map__OnClickShipsListShip (Map_o* __this, int32_t idx, const MethodInfo* method);` |
| `0x190dde4` | `ShowShipOnIndependentMissionDescription` | `void Map__ShowShipOnIndependentMissionDescription (Map_o* __this, Manifest_o* m, const MethodInfo* method);` |
| `0x190e3fc` | `ReturnShipFromIndependentMission` | `void Map__ReturnShipFromIndependentMission (Map_o* __this, const MethodInfo* method);` |
| `0x190e458` | `SelectTownAsNewBase` | `void Map__SelectTownAsNewBase (Map_o* __this, const MethodInfo* method);` |
| `0x190e514` | `OnPrepareScreenshot` | `void Map__OnPrepareScreenshot (Map_o* __this, const MethodInfo* method);` |
| `0x190e518` | `.ctor` | `void Map___ctor (Map_o* __this, const MethodInfo* method);` |
| `0x190e628` | `.cctor` | `void Map___cctor (const MethodInfo* method);` |
| `0x2e67e44` | `.ctor` | `void System_Xml_Schema_FacetsChecker_FacetsCompiler_Map___ctor (System_Xml_Schema_FacetsChecker_FacetsCompiler_Map_o __this, uint16_t m, System_String_o* r, const MethodInfo* method);` |

### `Location` — 21 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x18eaae8` | `InitR` | `void Location__InitR (Location_o* __this, const MethodInfo* method);` |
| `0x18eabbc` | `Awake` | `void Location__Awake (Location_o* __this, const MethodInfo* method);` |
| `0x18eac04` | `ChangeTownParty` | `void Location__ChangeTownParty (Location_o* __this, int32_t p, const MethodInfo* method);` |
| `0x18eac80` | `RestoreOriginalParty` | `void Location__RestoreOriginalParty (Location_o* __this, const MethodInfo* method);` |
| `0x18eac8c` | `OnEnable` | `void Location__OnEnable (Location_o* __this, const MethodInfo* method);` |
| `0x18eac90` | `UpdateOnEnable` | `void Location__UpdateOnEnable (Location_o* __this, const MethodInfo* method);` |
| `0x18eb480` | `InitIconMaterial` | `void Location__InitIconMaterial (Location_o* __this, const MethodInfo* method);` |
| `0x18ec908` | `Show` | `void Location__Show (Location_o* __this, const MethodInfo* method);` |
| `0x18eccb8` | `Hide` | `void Location__Hide (Location_o* __this, const MethodInfo* method);` |
| `0x18eccf4` | `GetParty` | `int32_t Location__GetParty (Location_o* __this, const MethodInfo* method);` |
| `0x18ecd84` | `GetExpensiveCargo` | `int32_t Location__GetExpensiveCargo (Location_o* __this, const MethodInfo* method);` |
| `0x18ece94` | `GetCheapCargo` | `int32_t Location__GetCheapCargo (Location_o* __this, const MethodInfo* method);` |
| `0x18ecfa4` | `IsVisible` | `bool Location__IsVisible (Location_o* __this, const MethodInfo* method);` |
| `0x18ecfc8` | `In` | `bool Location__In (Location_o* __this, int32_t a, const MethodInfo* method);` |
| `0x18ecfd8` | `Pos` | `UnityEngine_Vector3_o Location__Pos (Location_o* __this, const MethodInfo* method);` |
| `0x18ed000` | `GetName` | `System_String_o* Location__GetName (Location_o* __this, const MethodInfo* method);` |
| `0x18ed190` | `PrepareDescription` | `void Location__PrepareDescription (Location_o* __this, const MethodInfo* method);` |
| `0x18ef370` | `Click` | `void Location__Click (Location_o* __this, const MethodInfo* method);` |
| `0x18effc0` | `StartMissionMulti` | `void Location__StartMissionMulti (Location_o* __this, int32_t mType, const MethodInfo* method);` |
| `0x18f0398` | `StartMission` | `void Location__StartMission (Location_o* __this, const MethodInfo* method);` |
| `0x18f0644` | `.ctor` | `void Location___ctor (Location_o* __this, const MethodInfo* method);` |

### `Location_MULTI` — 11 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x18f320c` | `InitR` | `void Location_MULTI__InitR (Location_MULTI_o* __this, const MethodInfo* method);` |
| `0x18f32e0` | `Awake` | `void Location_MULTI__Awake (Location_MULTI_o* __this, const MethodInfo* method);` |
| `0x18f3368` | `GetOwnerFromServer` | `void Location_MULTI__GetOwnerFromServer (Location_MULTI_o* __this, const MethodInfo* method);` |
| `0x18f336c` | `OnEnable` | `void Location_MULTI__OnEnable (Location_MULTI_o* __this, const MethodInfo* method);` |
| `0x18f3400` | `InitIconMaterial` | `void Location_MULTI__InitIconMaterial (Location_MULTI_o* __this, const MethodInfo* method);` |
| `0x18f41a0` | `Show` | `void Location_MULTI__Show (Location_MULTI_o* __this, const MethodInfo* method);` |
| `0x18f42a8` | `Hide` | `void Location_MULTI__Hide (Location_MULTI_o* __this, const MethodInfo* method);` |
| `0x18f42e4` | `GetName` | `System_String_o* Location_MULTI__GetName (Location_MULTI_o* __this, const MethodInfo* method);` |
| `0x18f42ec` | `PrepareDescription` | `void Location_MULTI__PrepareDescription (Location_MULTI_o* __this, const MethodInfo* method);` |
| `0x18f42f0` | `Click` | `void Location_MULTI__Click (Location_MULTI_o* __this, const MethodInfo* method);` |
| `0x18f42f4` | `.ctor` | `void Location_MULTI___ctor (Location_MULTI_o* __this, const MethodInfo* method);` |

### `Location_GenerateBase` — 6 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x18f135c` | `Awake` | `void Location_GenerateBase__Awake (Location_GenerateBase_o* __this, const MethodInfo* method);` |
| `0x18f14d0` | `InitYielded` | `System_Collections_IEnumerator_o* Location_GenerateBase__InitYielded (Location_GenerateBase_o* __this, const MethodInfo* method);` |
| `0x18f1564` | `GetRandomPointAround` | `UnityEngine_Vector3_o Location_GenerateBase__GetRandomPointAround (Location_GenerateBase_o* __this, UnityEngine_Vector3_o pos, float radius, const MethodInfo* method);` |
| `0x18f16a8` | `GetFreeRandomPointAround` | `UnityEngine_Vector3_o Location_GenerateBase__GetFreeRandomPointAround (Location_GenerateBase_o* __this, UnityEngine_Vector3_o pos, float startRadius, float sphereRadius, const MethodInfo* method);` |
| `0x18f1834` | `GetCrateRandomPointAround` | `UnityEngine_Vector3_o Location_GenerateBase__GetCrateRandomPointAround (Location_GenerateBase_o* __this, UnityEngine_Vector3_o pos, const MethodInfo* method);` |
| `0x18f1a38` | `.ctor` | `void Location_GenerateBase___ctor (Location_GenerateBase_o* __this, const MethodInfo* method);` |

### `Location_GenerateIsland` — 6 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x18f1c24` | `Awake` | `void Location_GenerateIsland__Awake (Location_GenerateIsland_o* __this, const MethodInfo* method);` |
| `0x18f1d3c` | `InitYielded` | `System_Collections_IEnumerator_o* Location_GenerateIsland__InitYielded (Location_GenerateIsland_o* __this, const MethodInfo* method);` |
| `0x18f1dd0` | `GetRandomPointAround` | `UnityEngine_Vector3_o Location_GenerateIsland__GetRandomPointAround (Location_GenerateIsland_o* __this, UnityEngine_Vector3_o pos, float radius, const MethodInfo* method);` |
| `0x18f1f3c` | `GetFreeRandomPointAround` | `UnityEngine_Vector3_o Location_GenerateIsland__GetFreeRandomPointAround (Location_GenerateIsland_o* __this, UnityEngine_Vector3_o pos, float searchRadius, float sphereRadius, const MethodInfo* method);` |
| `0x18f229c` | `GetCrateRandomPointAround` | `UnityEngine_Vector3_o Location_GenerateIsland__GetCrateRandomPointAround (Location_GenerateIsland_o* __this, UnityEngine_Vector3_o pos, float sphereR, const MethodInfo* method);` |
| `0x18f245c` | `.ctor` | `void Location_GenerateIsland___ctor (Location_GenerateIsland_o* __this, const MethodInfo* method);` |

### `Location_GenerateTownIsland` — 4 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x18f29d4` | `Awake` | `void Location_GenerateTownIsland__Awake (Location_GenerateTownIsland_o* __this, const MethodInfo* method);` |
| `0x18f2c50` | `InitYielded` | `System_Collections_IEnumerator_o* Location_GenerateTownIsland__InitYielded (Location_GenerateTownIsland_o* __this, const MethodInfo* method);` |
| `0x18f2ce4` | `GetFreeRandomPointAround` | `UnityEngine_Vector3_o Location_GenerateTownIsland__GetFreeRandomPointAround (Location_GenerateTownIsland_o* __this, UnityEngine_Vector3_o pos, float searchRadius, float sphereRadius, const MethodInfo* method);` |
| `0x18f2f54` | `.ctor` | `void Location_GenerateTownIsland___ctor (Location_GenerateTownIsland_o* __this, const MethodInfo* method);` |

### `TownGenerator` — 14 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x1862684` | `Start` | `void TownGenerator__Start (TownGenerator_o* __this, const MethodInfo* method);` |
| `0x18626a4` | `StartYielded` | `System_Collections_IEnumerator_o* TownGenerator__StartYielded (TownGenerator_o* __this, const MethodInfo* method);` |
| `0x1862738` | `InitRandom` | `void TownGenerator__InitRandom (TownGenerator_o* __this, const MethodInfo* method);` |
| `0x1862748` | `Init` | `void TownGenerator__Init (TownGenerator_o* __this, const MethodInfo* method);` |
| `0x1863620` | `R` | `int32_t TownGenerator__R (TownGenerator_o* __this, int32_t i, const MethodInfo* method);` |
| `0x186367c` | `R` | `float TownGenerator__R (TownGenerator_o* __this, float i, const MethodInfo* method);` |
| `0x186368c` | `R` | `float TownGenerator__R (TownGenerator_o* __this, float a, float b, const MethodInfo* method);` |
| `0x1863694` | `S` | `float TownGenerator__S (TownGenerator_o* __this, const MethodInfo* method);` |
| `0x18636a4` | `GetY` | `float TownGenerator__GetY (TownGenerator_o* __this, UnityEngine_Vector3_o pos, const MethodInfo* method);` |
| `0x18637b0` | `CreateChurch` | `UnityEngine_Vector3_o TownGenerator__CreateChurch (TownGenerator_o* __this, UnityEngine_Vector3_o pos, float length, const MethodInfo* method);` |
| `0x1863930` | `CreateBlock` | `UnityEngine_Vector3_o TownGenerator__CreateBlock (TownGenerator_o* __this, UnityEngine_Vector3_o pos, float length, bool full, const MethodInfo* method);` |
| `0x1863ce8` | `CreateHouse` | `void TownGenerator__CreateHouse (TownGenerator_o* __this, UnityEngine_Vector3_o pos, UnityEngine_Quaternion_o rot, float scale, int32_t side, const MethodInfo* method);` |
| `0x1863ed8` | `GetZ` | `float TownGenerator__GetZ (TownGenerator_o* __this, const MethodInfo* method);` |
| `0x1863f8c` | `.ctor` | `void TownGenerator___ctor (TownGenerator_o* __this, const MethodInfo* method);` |

### `IslandGenerator` — 12 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x1774bd8` | `Start` | `void IslandGenerator__Start (IslandGenerator_o* __this, const MethodInfo* method);` |
| `0x1774bdc` | `SetSeed` | `void IslandGenerator__SetSeed (IslandGenerator_o* __this, int32_t s, const MethodInfo* method);` |
| `0x1774be4` | `SetGBAS` | `void IslandGenerator__SetGBAS (IslandGenerator_o* __this, UnityEngine_Vector4_o v, const MethodInfo* method);` |
| `0x1774bf4` | `SetHMap` | `void IslandGenerator__SetHMap (IslandGenerator_o* __this, UnityEngine_Texture2D_o* t, const MethodInfo* method);` |
| `0x1774bfc` | `InitRandom` | `void IslandGenerator__InitRandom (IslandGenerator_o* __this, const MethodInfo* method);` |
| `0x1775058` | `Init` | `void IslandGenerator__Init (IslandGenerator_o* __this, const MethodInfo* method);` |
| `0x17757c8` | `PrepareTexture` | `void IslandGenerator__PrepareTexture (IslandGenerator_o* __this, const MethodInfo* method);` |
| `0x1775acc` | `UpdateMesh` | `void IslandGenerator__UpdateMesh (IslandGenerator_o* __this, const MethodInfo* method);` |
| `0x1775c80` | `UpdateMeshCollider` | `void IslandGenerator__UpdateMeshCollider (IslandGenerator_o* __this, const MethodInfo* method);` |
| `0x1775d78` | `CreateTangent` | `void IslandGenerator__CreateTangent (IslandGenerator_o* __this, UnityEngine_Mesh_o* theMesh, const MethodInfo* method);` |
| `0x177624c` | `CastRay` | `void IslandGenerator__CastRay (IslandGenerator_o* __this, float changeH, bool change, const MethodInfo* method);` |
| `0x1776360` | `.ctor` | `void IslandGenerator___ctor (IslandGenerator_o* __this, const MethodInfo* method);` |

### `Weather` — 10 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x1885a7c` | `SetStorm` | `void Weather__SetStorm (bool a, const MethodInfo* method);` |
| `0x1885b10` | `Awake` | `void Weather__Awake (Weather_o* __this, const MethodInfo* method);` |
| `0x1885cc8` | `Start` | `void Weather__Start (Weather_o* __this, const MethodInfo* method);` |
| `0x1885ce8` | `StartYielded` | `System_Collections_IEnumerator_o* Weather__StartYielded (Weather_o* __this, const MethodInfo* method);` |
| `0x1885d7c` | `SetWindDirection` | `void Weather__SetWindDirection (UnityEngine_Vector3_o newDir, const MethodInfo* method);` |
| `0x1885eac` | `ChangeWind` | `System_Collections_IEnumerator_o* Weather__ChangeWind (Weather_o* __this, const MethodInfo* method);` |
| `0x1885f40` | `OnMultiplayerChangeWeatherWind` | `void Weather__OnMultiplayerChangeWeatherWind (float setChange, const MethodInfo* method);` |
| `0x1886010` | `Update` | `void Weather__Update (Weather_o* __this, const MethodInfo* method);` |
| `0x18861fc` | `.ctor` | `void Weather___ctor (Weather_o* __this, const MethodInfo* method);` |
| `0x188620c` | `.cctor` | `void Weather___cctor (const MethodInfo* method);` |

### `Pirates` — 6 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x17d9ebc` | `OnEnable` | `void Pirates__OnEnable (Pirates_o* __this, const MethodInfo* method);` |
| `0x17d9ec0` | `PrintOverview` | `void Pirates__PrintOverview (Pirates_o* __this, const MethodInfo* method);` |
| `0x17d9fb8` | `GetText` | `System_String_o* Pirates__GetText (Pirates_o* __this, int32_t i, const MethodInfo* method);` |
| `0x17da1b0` | `GetPirateLocation` | `int32_t Pirates__GetPirateLocation (Pirates_o* __this, int32_t i, const MethodInfo* method);` |
| `0x17da354` | `.ctor` | `void Pirates___ctor (Pirates_o* __this, const MethodInfo* method);` |
| `0x17da35c` | `.cctor` | `void Pirates___cctor (const MethodInfo* method);` |

### `Party` — 22 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x17d4b20` | `SetFriend` | `void Party__SetFriend (int32_t p1, int32_t p2, const MethodInfo* method);` |
| `0x17d864c` | `Awake` | `void Party__Awake (Party_o* __this, const MethodInfo* method);` |
| `0x17d87c8` | `ResetFriends` | `void Party__ResetFriends (const MethodInfo* method);` |
| `0x17d889c` | `OnResetPlayerHomeParty` | `void Party__OnResetPlayerHomeParty (int32_t prevHomeParty, const MethodInfo* method);` |
| `0x17d896c` | `GetFriend` | `int32_t Party__GetFriend (int32_t p, const MethodInfo* method);` |
| `0x17d8a08` | `GetRadarColor` | `int32_t Party__GetRadarColor (int32_t p, const MethodInfo* method);` |
| `0x17d8ab8` | `PartyToFlagIndex` | `int32_t Party__PartyToFlagIndex (int32_t p, int32_t type, const MethodInfo* method);` |
| `0x17d8d70` | `SetPlayer` | `void Party__SetPlayer (int32_t p, const MethodInfo* method);` |
| `0x17d8df0` | `IsPlayer` | `bool Party__IsPlayer (int32_t p, const MethodInfo* method);` |
| `0x17d8e6c` | `IsNetPlayer` | `bool Party__IsNetPlayer (int32_t p, const MethodInfo* method);` |
| `0x17d8f34` | `GetFlagMaterial` | `UnityEngine_Material_o* Party__GetFlagMaterial (int32_t p, const MethodInfo* method);` |
| `0x17d9064` | `GetFlagMaterial2` | `UnityEngine_Material_o* Party__GetFlagMaterial2 (int32_t p, const MethodInfo* method);` |
| `0x17d90f4` | `IsAvailable` | `bool Party__IsAvailable (int32_t p, const MethodInfo* method);` |
| `0x17d935c` | `GetRandomParty` | `int32_t Party__GetRandomParty (const MethodInfo* method);` |
| `0x17d94c0` | `GetRandomEnemyParty` | `int32_t Party__GetRandomEnemyParty (const MethodInfo* method);` |
| `0x17d9578` | `IsPirateAlive` | `bool Party__IsPirateAlive (int32_t p, const MethodInfo* method);` |
| `0x17d9760` | `IsPirate` | `bool Party__IsPirate (int32_t p, const MethodInfo* method);` |
| `0x17d9770` | `IsNation` | `bool Party__IsNation (int32_t p, const MethodInfo* method);` |
| `0x17d9780` | `GetRandomPirateParty` | `int32_t Party__GetRandomPirateParty (const MethodInfo* method);` |
| `0x17d9878` | `GetName` | `System_String_o* Party__GetName (int32_t p, const MethodInfo* method);` |
| `0x17d9944` | `.ctor` | `void Party___ctor (Party_o* __this, const MethodInfo* method);` |
| `0x17d994c` | `.cctor` | `void Party___cctor (const MethodInfo* method);` |

### `Job` — 39 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x188eb60` | `ActivateSideQuest` | `void Job__ActivateSideQuest (Job_o* __this, int32_t _area, int32_t _area2, const MethodInfo* method);` |
| `0x188eca8` | `GetArea` | `int32_t Job__GetArea (Job_o* __this, const MethodInfo* method);` |
| `0x188ecc0` | `Generate` | `void Job__Generate (Job_o* __this, const MethodInfo* method);` |
| `0x188f040` | `GeneratePassenger` | `void Job__GeneratePassenger (Job_o* __this, const MethodInfo* method);` |
| `0x188f144` | `GenerateSmuggle` | `void Job__GenerateSmuggle (Job_o* __this, const MethodInfo* method);` |
| `0x188f1b8` | `GenerateEscort` | `void Job__GenerateEscort (Job_o* __this, const MethodInfo* method);` |
| `0x188f2fc` | `GenerateCure` | `void Job__GenerateCure (Job_o* __this, const MethodInfo* method);` |
| `0x188f3fc` | `GenerateCaptureShip` | `void Job__GenerateCaptureShip (Job_o* __this, System_Int32_array* freeMisLoc, const MethodInfo* method);` |
| `0x188f4f4` | `GenerateAttackTown` | `void Job__GenerateAttackTown (Job_o* __this, const MethodInfo* method);` |
| `0x188f5bc` | `GenerateProtectTown` | `void Job__GenerateProtectTown (Job_o* __this, const MethodInfo* method);` |
| `0x188f6b4` | `GenerateCargo` | `void Job__GenerateCargo (Job_o* __this, const MethodInfo* method);` |
| `0x188f83c` | `Check` | `System_String_o* Job__Check (Job_o* __this, const MethodInfo* method);` |
| `0x188f984` | `CheckPassenger` | `System_String_o* Job__CheckPassenger (Job_o* __this, const MethodInfo* method);` |
| `0x188fc84` | `CheckCure` | `System_String_o* Job__CheckCure (Job_o* __this, const MethodInfo* method);` |
| `0x188fee0` | `CheckEscort` | `System_String_o* Job__CheckEscort (Job_o* __this, const MethodInfo* method);` |
| `0x1890110` | `CheckAttackTown` | `System_String_o* Job__CheckAttackTown (Job_o* __this, const MethodInfo* method);` |
| `0x189022c` | `CheckProtectTown` | `System_String_o* Job__CheckProtectTown (Job_o* __this, const MethodInfo* method);` |
| `0x1890348` | `CheckCargo` | `System_String_o* Job__CheckCargo (Job_o* __this, const MethodInfo* method);` |
| `0x18905b4` | `CheckCaptureShip` | `System_String_o* Job__CheckCaptureShip (Job_o* __this, const MethodInfo* method);` |
| `0x1890710` | `IsTownArea` | `bool Job__IsTownArea (Job_o* __this, int32_t area, const MethodInfo* method);` |
| `0x1890720` | `Clear` | `void Job__Clear (Job_o* __this, const MethodInfo* method);` |
| `0x1890778` | `Has` | `bool Job__Has (Job_o* __this, const MethodInfo* method);` |
| `0x1890788` | `GetArea2` | `int32_t Job__GetArea2 (Job_o* __this, const MethodInfo* method);` |
| `0x18907a0` | `GetStartArea` | `int32_t Job__GetStartArea (Job_o* __this, const MethodInfo* method);` |
| `0x18907b8` | `GetJobType` | `int32_t Job__GetJobType (Job_o* __this, const MethodInfo* method);` |
| `0x18907c0` | `IsJobOnMission` | `bool Job__IsJobOnMission (Job_o* __this, const MethodInfo* method);` |
| `0x1890840` | `IsJobCaptureShip` | `bool Job__IsJobCaptureShip (Job_o* __this, const MethodInfo* method);` |
| `0x18908c0` | `IsJobAttackTown` | `bool Job__IsJobAttackTown (Job_o* __this, const MethodInfo* method);` |
| `0x1890940` | `GetLocationText` | `System_String_o* Job__GetLocationText (Job_o* __this, const MethodInfo* method);` |
| `0x1890dc4` | `GetText` | `System_String_o* Job__GetText (Job_o* __this, const MethodInfo* method);` |
| `0x1890f7c` | `GetTextPassenger` | `System_String_o* Job__GetTextPassenger (Job_o* __this, const MethodInfo* method);` |
| `0x18913bc` | `GetTextCure` | `System_String_o* Job__GetTextCure (Job_o* __this, const MethodInfo* method);` |
| `0x18914a4` | `GetTextCargo` | `System_String_o* Job__GetTextCargo (Job_o* __this, const MethodInfo* method);` |
| `0x18915d4` | `GetTextEscort` | `System_String_o* Job__GetTextEscort (Job_o* __this, const MethodInfo* method);` |
| `0x1891704` | `GetTextAttackTown` | `System_String_o* Job__GetTextAttackTown (Job_o* __this, const MethodInfo* method);` |
| `0x18917ec` | `GetTextProtectTown` | `System_String_o* Job__GetTextProtectTown (Job_o* __this, const MethodInfo* method);` |
| `0x18918d4` | `GetTextSmuggle` | `System_String_o* Job__GetTextSmuggle (Job_o* __this, const MethodInfo* method);` |
| `0x1891a04` | `GetTextCaptureShip` | `System_String_o* Job__GetTextCaptureShip (Job_o* __this, const MethodInfo* method);` |
| `0x1891ab0` | `.ctor` | `void Job___ctor (Job_o* __this, const MethodInfo* method);` |

### `TaskManager` — 11 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x185d3d0` | `Awake` | `void TaskManager__Awake (TaskManager_o* __this, const MethodInfo* method);` |
| `0x185d45c` | `OpenWindow` | `void TaskManager__OpenWindow (const MethodInfo* method);` |
| `0x185d558` | `Update` | `void TaskManager__Update (TaskManager_o* __this, const MethodInfo* method);` |
| `0x185e4d4` | `NextTask` | `void TaskManager__NextTask (const MethodInfo* method);` |
| `0x185e658` | `SetTask` | `void TaskManager__SetTask (int32_t i, const MethodInfo* method);` |
| `0x185e6dc` | `IsReadyForBattle` | `bool TaskManager__IsReadyForBattle (const MethodInfo* method);` |
| `0x185e7a8` | `AttackTown` | `void TaskManager__AttackTown (const MethodInfo* method);` |
| `0x185e82c` | `SolveTownsTask` | `void TaskManager__SolveTownsTask (const MethodInfo* method);` |
| `0x185e878` | `MoveCargo` | `void TaskManager__MoveCargo (const MethodInfo* method);` |
| `0x185e8c4` | `SolveAbordage` | `void TaskManager__SolveAbordage (const MethodInfo* method);` |
| `0x185e948` | `.ctor` | `void TaskManager___ctor (TaskManager_o* __this, const MethodInfo* method);` |

### `SideQuestsManager` — 99 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x184b8a4` | `InitInstance` | `void SideQuestsManager__InitInstance (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x184b908` | `Awake` | `void SideQuestsManager__Awake (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x184b96c` | `OnDestroy` | `void SideQuestsManager__OnDestroy (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x184ba34` | `Start` | `void SideQuestsManager__Start (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x184ba54` | `StartYielded` | `System_Collections_IEnumerator_o* SideQuestsManager__StartYielded (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x184bac8` | `Update` | `void SideQuestsManager__Update (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x184bd98` | `ActiveQuestJob_ShowIntermediateDialog` | `void SideQuestsManager__ActiveQuestJob_ShowIntermediateDialog (int32_t num, const MethodInfo* method);` |
| `0x184c0a0` | `DumpXmlItems` | `void SideQuestsManager__DumpXmlItems (const MethodInfo* method);` |
| `0x184c0a4` | `Init` | `void SideQuestsManager__Init (const MethodInfo* method);` |
| `0x184c1e0` | `InitFromTestWWW` | `System_Collections_IEnumerator_o* SideQuestsManager__InitFromTestWWW (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x184c254` | `InitFromFiles` | `void SideQuestsManager__InitFromFiles (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x184c2a8` | `GetSaveString` | `System_String_o* SideQuestsManager__GetSaveString (const MethodInfo* method);` |
| `0x184cb20` | `LoadFromString` | `void SideQuestsManager__LoadFromString (System_String_o* save, const MethodInfo* method);` |
| `0x184cf64` | `ClearAllMembers` | `void SideQuestsManager__ClearAllMembers (const MethodInfo* method);` |
| `0x184d024` | `TestResetAllSolvedQuests` | `void SideQuestsManager__TestResetAllSolvedQuests (const MethodInfo* method);` |
| `0x184d1cc` | `FillEnabledQuestsIcons` | `void SideQuestsManager__FillEnabledQuestsIcons (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x184d61c` | `TestSolveActiveSideQuest` | `void SideQuestsManager__TestSolveActiveSideQuest (const MethodInfo* method);` |
| `0x184d6e0` | `SolveActiveQuest` | `void SideQuestsManager__SolveActiveQuest (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x184dc90` | `OnTestShowSolvedQuests` | `void SideQuestsManager__OnTestShowSolvedQuests (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x184e058` | `FillTestSetSolvedQuests` | `void SideQuestsManager__FillTestSetSolvedQuests (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x184e4d4` | `OnTestSetSolvedQuestUID` | `void SideQuestsManager__OnTestSetSolvedQuestUID (SideQuestsManager_o* __this, int32_t questUID, const MethodInfo* method);` |
| `0x184e934` | `SetSolvedQuest` | `void SideQuestsManager__SetSolvedQuest (SideQuestsManager_o* __this, int32_t questLineUID, int32_t questUID, int32_t day, const MethodInfo* method);` |
| `0x184ea24` | `GetNextQuest` | `HNGquest_ProjectItem_o* SideQuestsManager__GetNextQuest (SideQuestsManager_o* __this, HNGquest_ProjectItem_o* afterQuest, const MethodInfo* method);` |
| `0x184eaf0` | `SetSolvedQuest` | `void SideQuestsManager__SetSolvedQuest (SideQuestsManager_o* __this, HNGquest_ProjectItem_o* quest, const MethodInfo* method);` |
| `0x184eb74` | `IsSolvedQuest` | `bool SideQuestsManager__IsSolvedQuest (SideQuestsManager_o* __this, int32_t questUID, const MethodInfo* method);` |
| `0x184ebe8` | `IsSolvedQuest` | `bool SideQuestsManager__IsSolvedQuest (SideQuestsManager_o* __this, HNGquest_ProjectItem_o* quest, const MethodInfo* method);` |
| `0x184ed78` | `IncreaseReplayedQuestsCount` | `void SideQuestsManager__IncreaseReplayedQuestsCount (SideQuestsManager_o* __this, int32_t questLineUID, const MethodInfo* method);` |
| `0x184ee50` | `GetReplayedQuestsCount` | `int32_t SideQuestsManager__GetReplayedQuestsCount (SideQuestsManager_o* __this, int32_t questLineUID, const MethodInfo* method);` |
| `0x184ef24` | `CanReplaySideQuests` | `bool SideQuestsManager__CanReplaySideQuests (SideQuestsManager_o* __this, int32_t questUID, int32_t maxReplayCnt, const MethodInfo* method);` |
| `0x184f034` | `OnReplaySideQuests1` | `void SideQuestsManager__OnReplaySideQuests1 (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x184f1a8` | `OnReplaySideQuests2` | `void SideQuestsManager__OnReplaySideQuests2 (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x184f31c` | `GetEnabledQuests` | `System_Collections_Generic_List_ProjectItem__o* SideQuestsManager__GetEnabledQuests (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x184fa40` | `OnClickSideQuest` | `void SideQuestsManager__OnClickSideQuest (SideQuestsManager_o* __this, int32_t iconIdx, const MethodInfo* method);` |
| `0x185037c` | `GetQuestTextWithParams` | `System_String_o* SideQuestsManager__GetQuestTextWithParams (SideQuestsManager_o* __this, HNGquest_ProjectItem_o* quest, System_String_o* trl, const MethodInfo* method);` |
| `0x18509c0` | `GetQuestType` | `int32_t SideQuestsManager__GetQuestType (SideQuestsManager_o* __this, HNGquest_ProjectItem_o* quest, const MethodInfo* method);` |
| `0x1850a40` | `WindowQuestResultCallback` | `void SideQuestsManager__WindowQuestResultCallback (SideQuestsManager_o* __this, int32_t ret, const MethodInfo* method);` |
| `0x185159c` | `WindowQuestCustomChoicesResultCallback` | `void SideQuestsManager__WindowQuestCustomChoicesResultCallback (SideQuestsManager_o* __this, int32_t idx, const MethodInfo* method);` |
| `0x1851904` | `AddQuestRewards` | `void SideQuestsManager__AddQuestRewards (SideQuestsManager_o* __this, HNGquest_ProjectItem_o* quest, const MethodInfo* method);` |
| `0x1851ebc` | `ExecuteFinishedCustomActions` | `void SideQuestsManager__ExecuteFinishedCustomActions (SideQuestsManager_o* __this, HNGquest_ProjectItem_o* quest, const MethodInfo* method);` |
| `0x1852190` | `CacheQuestTownNames` | `void SideQuestsManager__CacheQuestTownNames (SideQuestsManager_o* __this, HNGquest_ProjectItem_o* quest, const MethodInfo* method);` |
| `0x1852460` | `GenerateActiveQuestArea` | `int32_t SideQuestsManager__GenerateActiveQuestArea (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x18526f4` | `WindowQuestBriefiengCallback` | `void SideQuestsManager__WindowQuestBriefiengCallback (SideQuestsManager_o* __this, int32_t ret, const MethodInfo* method);` |
| `0x1852778` | `GetQuestRewardText` | `System_String_o* SideQuestsManager__GetQuestRewardText (SideQuestsManager_o* __this, HNGquest_ProjectItem_o* quest, bool endL, const MethodInfo* method);` |
| `0x1852e68` | `IsQuestAtTown` | `bool SideQuestsManager__IsQuestAtTown (SideQuestsManager_o* __this, int32_t type, const MethodInfo* method);` |
| `0x1852f50` | `IsQuestAtMission` | `bool SideQuestsManager__IsQuestAtMission (SideQuestsManager_o* __this, int32_t type, const MethodInfo* method);` |
| `0x1852f68` | `SolveQuestMessageCallback` | `void SideQuestsManager__SolveQuestMessageCallback (SideQuestsManager_o* __this, int32_t ret, const MethodInfo* method);` |
| `0x1852f88` | `RestartMission` | `System_Collections_IEnumerator_o* SideQuestsManager__RestartMission (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x1852fe0` | `FailActiveQuest` | `void SideQuestsManager__FailActiveQuest (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x1853030` | `FailActiveQuest` | `void SideQuestsManager__FailActiveQuest (SideQuestsManager_o* __this, bool restartMission, bool showFailedDialog, System_String_o* failedDialogId, const MethodInfo* method);` |
| `0x1853494` | `FailActiveQuest` | `void SideQuestsManager__FailActiveQuest (SideQuestsManager_o* __this, bool restartMission, bool showFailedDialog, const MethodInfo* method);` |
| `0x18534f0` | `WindowQuestRestartMissionCallback` | `void SideQuestsManager__WindowQuestRestartMissionCallback (SideQuestsManager_o* __this, int32_t ret, const MethodInfo* method);` |
| `0x1853510` | `IsTownArea` | `bool SideQuestsManager__IsTownArea (SideQuestsManager_o* __this, int32_t area, const MethodInfo* method);` |
| `0x1853520` | `CheckFinished_SailToTown` | `void SideQuestsManager__CheckFinished_SailToTown (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x1853648` | `CheckFinished_TransportCargoToTown` | `void SideQuestsManager__CheckFinished_TransportCargoToTown (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x1853850` | `CheckFinished_EscortShip` | `void SideQuestsManager__CheckFinished_EscortShip (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x1853978` | `CheckFinished_AttackTown` | `void SideQuestsManager__CheckFinished_AttackTown (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x1853ac4` | `CheckFinishedOnMission_WrongArea` | `bool SideQuestsManager__CheckFinishedOnMission_WrongArea (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x1853ba4` | `CheckFinished_FindTreasure` | `bool SideQuestsManager__CheckFinished_FindTreasure (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x1853bac` | `GetShowGiverTownOnMap` | `int32_t SideQuestsManager__GetShowGiverTownOnMap (const MethodInfo* method);` |
| `0x1853c64` | `ActiveQuestJob_QuestType` | `int32_t SideQuestsManager__ActiveQuestJob_QuestType (const MethodInfo* method);` |
| `0x1853d4c` | `ActiveQuestJob_Check` | `System_String_o* SideQuestsManager__ActiveQuestJob_Check (const MethodInfo* method);` |
| `0x185402c` | `ActiveQuestJob_GetRandomSeedFromQuest` | `int32_t SideQuestsManager__ActiveQuestJob_GetRandomSeedFromQuest (const MethodInfo* method);` |
| `0x185410c` | `ActiveQuestJob_Clear` | `void SideQuestsManager__ActiveQuestJob_Clear (const MethodInfo* method);` |
| `0x185416c` | `ActiveQuestJob_LocationText` | `System_String_o* SideQuestsManager__ActiveQuestJob_LocationText (const MethodInfo* method);` |
| `0x18541b8` | `ActiveQuestJob_DescriptionText` | `System_String_o* SideQuestsManager__ActiveQuestJob_DescriptionText (const MethodInfo* method);` |
| `0x1854300` | `ActiveQuestJob_IsOnMission` | `bool SideQuestsManager__ActiveQuestJob_IsOnMission (const MethodInfo* method);` |
| `0x1854404` | `ActiveQuestJob_OnVictory` | `bool SideQuestsManager__ActiveQuestJob_OnVictory (const MethodInfo* method);` |
| `0x1854564` | `ActiveQuestJob_OnDefeat` | `bool SideQuestsManager__ActiveQuestJob_OnDefeat (const MethodInfo* method);` |
| `0x1854754` | `ActiveQuestJob_GetMissionEnemyShips` | `System_Int32_array* SideQuestsManager__ActiveQuestJob_GetMissionEnemyShips (int32_t wave, const MethodInfo* method);` |
| `0x1854b68` | `ActiveQuestJob_GetMissionEnemyShipsWavesCount` | `int32_t SideQuestsManager__ActiveQuestJob_GetMissionEnemyShipsWavesCount (const MethodInfo* method);` |
| `0x1854d4c` | `ActiveQuestJob_GetIntermediateDialog` | `System_String_o* SideQuestsManager__ActiveQuestJob_GetIntermediateDialog (int32_t num, const MethodInfo* method);` |
| `0x1854fb8` | `ActiveQuestJob_IsOneShipRemainingForNextWave` | `bool SideQuestsManager__ActiveQuestJob_IsOneShipRemainingForNextWave (const MethodInfo* method);` |
| `0x1855108` | `ActiveQuestJob_GetMissionEnemyParty` | `int32_t SideQuestsManager__ActiveQuestJob_GetMissionEnemyParty (const MethodInfo* method);` |
| `0x1855210` | `ActiveQuestJob_GetMissionEnemyAIBehaviour` | `int32_t SideQuestsManager__ActiveQuestJob_GetMissionEnemyAIBehaviour (const MethodInfo* method);` |
| `0x1855348` | `ActiveQuestJob_IsMissionSailToTown` | `bool SideQuestsManager__ActiveQuestJob_IsMissionSailToTown (const MethodInfo* method);` |
| `0x1855434` | `ActiveQuestJob_IsMissionSailToTown` | `bool SideQuestsManager__ActiveQuestJob_IsMissionSailToTown (int32_t area, const MethodInfo* method);` |
| `0x1855558` | `ActiveQuestJob_IsMissionCapture` | `bool SideQuestsManager__ActiveQuestJob_IsMissionCapture (const MethodInfo* method);` |
| `0x1855644` | `ActiveQuestJob_IsMissionAttackTown` | `bool SideQuestsManager__ActiveQuestJob_IsMissionAttackTown (const MethodInfo* method);` |
| `0x1855730` | `ActiveQuestJob_IsMissionAttackTown` | `bool SideQuestsManager__ActiveQuestJob_IsMissionAttackTown (int32_t area, const MethodInfo* method);` |
| `0x1855854` | `ActiveQuestJob_IsMissionFindTreasure` | `bool SideQuestsManager__ActiveQuestJob_IsMissionFindTreasure (const MethodInfo* method);` |
| `0x1855940` | `ActiveQuestJob_GetMissionFindTreasureDifficulty` | `int32_t SideQuestsManager__ActiveQuestJob_GetMissionFindTreasureDifficulty (const MethodInfo* method);` |
| `0x1855a5c` | `ActiveQuestJob_FoundTreasureOnIsland` | `void SideQuestsManager__ActiveQuestJob_FoundTreasureOnIsland (const MethodInfo* method);` |
| `0x1855b54` | `ActiveQuestJob_FailedTreasureOnIsland` | `bool SideQuestsManager__ActiveQuestJob_FailedTreasureOnIsland (const MethodInfo* method);` |
| `0x1855c84` | `ActiveQuestJob_GetMinimumCaptureShipCount` | `int32_t SideQuestsManager__ActiveQuestJob_GetMinimumCaptureShipCount (const MethodInfo* method);` |
| `0x1855db8` | `ActiveQuestJob_IsMissionEscort` | `bool SideQuestsManager__ActiveQuestJob_IsMissionEscort (const MethodInfo* method);` |
| `0x1855ea4` | `ActiveQuestJob_GetEscortedShips` | `System_Int32_array* SideQuestsManager__ActiveQuestJob_GetEscortedShips (const MethodInfo* method);` |
| `0x185610c` | `ActiveQuestJob_GetEscortedShipsNames` | `System_String_array* SideQuestsManager__ActiveQuestJob_GetEscortedShipsNames (const MethodInfo* method);` |
| `0x1856218` | `ActiveQuestJob_GetEscortedParty` | `int32_t SideQuestsManager__ActiveQuestJob_GetEscortedParty (const MethodInfo* method);` |
| `0x1856320` | `ActiveQuestJob_GetRescueShips` | `System_Int32_array* SideQuestsManager__ActiveQuestJob_GetRescueShips (const MethodInfo* method);` |
| `0x1856588` | `ActiveQuestJob_GetRescueShipsNames` | `System_String_array* SideQuestsManager__ActiveQuestJob_GetRescueShipsNames (const MethodInfo* method);` |
| `0x1856694` | `ActiveQuestJob_GetRescueParty` | `int32_t SideQuestsManager__ActiveQuestJob_GetRescueParty (const MethodInfo* method);` |
| `0x185679c` | `IsSelectingExtraBaseAsReward` | `bool SideQuestsManager__IsSelectingExtraBaseAsReward (const MethodInfo* method);` |
| `0x1856868` | `OnSelectedExtraBaseAsReward` | `void SideQuestsManager__OnSelectedExtraBaseAsReward (int32_t area, const MethodInfo* method);` |
| `0x1856964` | `IsEnabledQuestsGiverTown` | `bool SideQuestsManager__IsEnabledQuestsGiverTown (int32_t area, const MethodInfo* method);` |
| `0x1856b2c` | `IsLockedPortugalParole` | `bool SideQuestsManager__IsLockedPortugalParole (const MethodInfo* method);` |
| `0x1856bec` | `IsLockedPortugalMarque` | `bool SideQuestsManager__IsLockedPortugalMarque (const MethodInfo* method);` |
| `0x1856cac` | `IsDisabledBaseSiege` | `bool SideQuestsManager__IsDisabledBaseSiege (const MethodInfo* method);` |
| `0x1856d6c` | `.ctor` | `void SideQuestsManager___ctor (SideQuestsManager_o* __this, const MethodInfo* method);` |
| `0x1856d74` | `.cctor` | `void SideQuestsManager___cctor (const MethodInfo* method);` |

### `ShipsManager` — 45 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x1843960` | `Awake` | `void ShipsManager__Awake (ShipsManager_o* __this, const MethodInfo* method);` |
| `0x1843a1c` | `Start` | `void ShipsManager__Start (ShipsManager_o* __this, const MethodInfo* method);` |
| `0x1843a3c` | `StartYielded` | `System_Collections_IEnumerator_o* ShipsManager__StartYielded (ShipsManager_o* __this, const MethodInfo* method);` |
| `0x1843abc` | `GetShips` | `Ship_array* ShipsManager__GetShips (const MethodInfo* method);` |
| `0x1843b14` | `SpawnShip` | `Ship_o* ShipsManager__SpawnShip (int32_t typeID, UnityEngine_Vector3_o pos, float heading, const MethodInfo* method);` |
| `0x1843bf0` | `OnShipSetFireAfterCrewDied` | `void ShipsManager__OnShipSetFireAfterCrewDied (Ship_o* ship, const MethodInfo* method);` |
| `0x1843c50` | `GetCountOfShipSetFireAfterCrewDied` | `int32_t ShipsManager__GetCountOfShipSetFireAfterCrewDied (const MethodInfo* method);` |
| `0x1843ca8` | `Add` | `void ShipsManager__Add (Ship_o* ship, const MethodInfo* method);` |
| `0x1843f64` | `Remove` | `void ShipsManager__Remove (Ship_o* ship, const MethodInfo* method);` |
| `0x18440cc` | `GetAllShips` | `Ship_array* ShipsManager__GetAllShips (const MethodInfo* method);` |
| `0x1844144` | `GetAllShipsOfParty` | `Ship_array* ShipsManager__GetAllShipsOfParty (int32_t party, const MethodInfo* method);` |
| `0x1844384` | `GetAllNonNetPlayerShips` | `Ship_array* ShipsManager__GetAllNonNetPlayerShips (const MethodInfo* method);` |
| `0x184461c` | `GetNumberShipsOfPartyRange` | `int32_t ShipsManager__GetNumberShipsOfPartyRange (int32_t party1, int32_t party2, const MethodInfo* method);` |
| `0x184474c` | `FindNearestShipEnemyParty` | `Ship_o* ShipsManager__FindNearestShipEnemyParty (Ship_o* ship, const MethodInfo* method);` |
| `0x1844a34` | `FindNearestShip` | `Ship_o* ShipsManager__FindNearestShip (UnityEngine_Vector3_o pos, float range, const MethodInfo* method);` |
| `0x1844b94` | `CanOpenMap` | `bool ShipsManager__CanOpenMap (const MethodInfo* method);` |
| `0x1844e08` | `GetWhiteFlagShipInDist` | `Ship_o* ShipsManager__GetWhiteFlagShipInDist (Ship_o* ship, float distance, const MethodInfo* method);` |
| `0x1844fbc` | `IsEnemyShip` | `bool ShipsManager__IsEnemyShip (int32_t party, const MethodInfo* method);` |
| `0x1845138` | `IsEnemyShip` | `bool ShipsManager__IsEnemyShip (int32_t party, Ship_array* exceptShips, const MethodInfo* method);` |
| `0x184532c` | `CountEnemyShips` | `int32_t ShipsManager__CountEnemyShips (int32_t party, Ship_array* exceptShips, const MethodInfo* method);` |
| `0x1845524` | `CountEnemyShips` | `int32_t ShipsManager__CountEnemyShips (int32_t party, const MethodInfo* method);` |
| `0x18456a4` | `IsAliveEnemyWhiteFlagShip` | `bool ShipsManager__IsAliveEnemyWhiteFlagShip (int32_t party, const MethodInfo* method);` |
| `0x184587c` | `CountAliveEnemyWhiteFlagOrCapturedShips` | `int32_t ShipsManager__CountAliveEnemyWhiteFlagOrCapturedShips (int32_t party, const MethodInfo* method);` |
| `0x1845a68` | `IsEnemyShipInArea` | `bool ShipsManager__IsEnemyShipInArea (const MethodInfo* method);` |
| `0x1845bc8` | `RemovePartyShips` | `void ShipsManager__RemovePartyShips (int32_t party, const MethodInfo* method);` |
| `0x1845e28` | `GetNumberOfPartyShips` | `int32_t ShipsManager__GetNumberOfPartyShips (int32_t party, bool onlyAlive, bool includeCargo, const MethodInfo* method);` |
| `0x1845fa0` | `GetNumberOfNonNetPlayerShips` | `int32_t ShipsManager__GetNumberOfNonNetPlayerShips (bool onlyAlive, bool includeCargo, const MethodInfo* method);` |
| `0x1846140` | `FindMultiplayerShip` | `Ship_o* ShipsManager__FindMultiplayerShip (int32_t party, int32_t multiplayerID, const MethodInfo* method);` |
| `0x1846264` | `FindFortTarget` | `Ship_o* ShipsManager__FindFortTarget (UnityEngine_Vector3_o pos, UnityEngine_Vector3_o dir, const MethodInfo* method);` |
| `0x1846568` | `FindBaseFortTarget` | `Ship_o* ShipsManager__FindBaseFortTarget (UnityEngine_Vector3_o pos, UnityEngine_Vector3_o dir, const MethodInfo* method);` |
| `0x1846880` | `FindNearestShipInDirection` | `Ship_o* ShipsManager__FindNearestShipInDirection (Ship_o* ship, UnityEngine_Vector3_o pos, UnityEngine_Vector3_o dir, const MethodInfo* method);` |
| `0x1846b10` | `FindShipToBoard` | `Ship_o* ShipsManager__FindShipToBoard (Ship_o* ship, const MethodInfo* method);` |
| `0x1846b6c` | `FindShipToBoard` | `Ship_o* ShipsManager__FindShipToBoard (Ship_o* ship, float range, const MethodInfo* method);` |
| `0x1846da8` | `FindShipToFight` | `Ship_o* ShipsManager__FindShipToFight (Ship_o* ship, const MethodInfo* method);` |
| `0x184704c` | `FindShipToAIFight` | `Ship_o* ShipsManager__FindShipToAIFight (Ship_o* ship, const MethodInfo* method);` |
| `0x18472f0` | `FindMultiplayerBarrel` | `BarrelTrap_o* ShipsManager__FindMultiplayerBarrel (int32_t barrelMultiplayerID, const MethodInfo* method);` |
| `0x1847484` | `IsBarrelInDist` | `bool ShipsManager__IsBarrelInDist (UnityEngine_Vector3_o pos, float distance, const MethodInfo* method);` |
| `0x1847644` | `AddBarrel` | `void ShipsManager__AddBarrel (BarrelTrap_o* barrel, const MethodInfo* method);` |
| `0x1847718` | `RemoveBarrel` | `void ShipsManager__RemoveBarrel (BarrelTrap_o* barrel, const MethodInfo* method);` |
| `0x1847874` | `AddCargoPickup` | `void ShipsManager__AddCargoPickup (CargoPickup_o* pickup, const MethodInfo* method);` |
| `0x1847948` | `RemoveCargoPickup` | `void ShipsManager__RemoveCargoPickup (CargoPickup_o* pickup, const MethodInfo* method);` |
| `0x1847aa4` | `FindMultiplayerCargoPickup` | `CargoPickup_o* ShipsManager__FindMultiplayerCargoPickup (int32_t multiplayerID, const MethodInfo* method);` |
| `0x1847c38` | `RecreateCargoPickups` | `void ShipsManager__RecreateCargoPickups (const MethodInfo* method);` |
| `0x1847d60` | `.ctor` | `void ShipsManager___ctor (ShipsManager_o* __this, const MethodInfo* method);` |
| `0x1847d68` | `.cctor` | `void ShipsManager___cctor (const MethodInfo* method);` |

### `ShipAI` — 21 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x18060cc` | `Awake` | `void ShipAI__Awake (ShipAI_o* __this, const MethodInfo* method);` |
| `0x1806168` | `Start` | `void ShipAI__Start (ShipAI_o* __this, const MethodInfo* method);` |
| `0x1806188` | `StartYielded` | `System_Collections_IEnumerator_o* ShipAI__StartYielded (ShipAI_o* __this, const MethodInfo* method);` |
| `0x180621c` | `OnDisable` | `void ShipAI__OnDisable (ShipAI_o* __this, const MethodInfo* method);` |
| `0x18062c4` | `SetBehaviour` | `void ShipAI__SetBehaviour (ShipAI_o* __this, int32_t t, const MethodInfo* method);` |
| `0x1806404` | `CheckEscape` | `System_Collections_IEnumerator_o* ShipAI__CheckEscape (ShipAI_o* __this, const MethodInfo* method);` |
| `0x1806470` | `BehaviourFollowAndAvoid` | `void ShipAI__BehaviourFollowAndAvoid (ShipAI_o* __this, bool on, const MethodInfo* method);` |
| `0x180647c` | `CheckCollision` | `System_Collections_IEnumerator_o* ShipAI__CheckCollision (ShipAI_o* __this, const MethodInfo* method);` |
| `0x1806510` | `CastFire` | `bool ShipAI__CastFire (ShipAI_o* __this, int32_t d, const MethodInfo* method);` |
| `0x1806a64` | `CheckDistanceFromStartPoint` | `System_Collections_IEnumerator_o* ShipAI__CheckDistanceFromStartPoint (ShipAI_o* __this, const MethodInfo* method);` |
| `0x1806af8` | `CheckTarget` | `System_Collections_IEnumerator_o* ShipAI__CheckTarget (ShipAI_o* __this, const MethodInfo* method);` |
| `0x1806bb4` | `StartFight` | `void ShipAI__StartFight (ShipAI_o* __this, const MethodInfo* method);` |
| `0x1806bc0` | `EndFight` | `void ShipAI__EndFight (ShipAI_o* __this, const MethodInfo* method);` |
| `0x1806bc8` | `IsOnDuty` | `bool ShipAI__IsOnDuty (ShipAI_o* __this, const MethodInfo* method);` |
| `0x1806d18` | `Update` | `void ShipAI__Update (ShipAI_o* __this, const MethodInfo* method);` |
| `0x1808140` | `SailBackToStartPoint` | `float ShipAI__SailBackToStartPoint (ShipAI_o* __this, const MethodInfo* method);` |
| `0x1808418` | `Fire` | `void ShipAI__Fire (ShipAI_o* __this, int32_t dir, const MethodInfo* method);` |
| `0x18085ac` | `OnHitGround` | `void ShipAI__OnHitGround (ShipAI_o* __this, UnityEngine_Vector3_o hitPoint, const MethodInfo* method);` |
| `0x18085b0` | `PlayerAIChooseAmmo` | `void ShipAI__PlayerAIChooseAmmo (ShipAI_o* __this, const MethodInfo* method);` |
| `0x18085b4` | `.ctor` | `void ShipAI___ctor (ShipAI_o* __this, const MethodInfo* method);` |
| `0x18085c4` | `.cctor` | `void ShipAI___cctor (const MethodInfo* method);` |

### `MissionManagerNew` — 5 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x1915dfc` | `Start` | `void MissionManagerNew__Start (MissionManagerNew_o* __this, const MethodInfo* method);` |
| `0x1915e1c` | `StartYielded` | `System_Collections_IEnumerator_o* MissionManagerNew__StartYielded (MissionManagerNew_o* __this, const MethodInfo* method);` |
| `0x1915e9c` | `Rummors` | `Mission_o* MissionManagerNew__Rummors (int32_t b, const MethodInfo* method);` |
| `0x1915f98` | `AddMission` | `bool MissionManagerNew__AddMission (const MethodInfo* method);` |
| `0x1916114` | `.ctor` | `void MissionManagerNew___ctor (MissionManagerNew_o* __this, const MethodInfo* method);` |

### `TownsParty` — 3 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x18641d8` | `UpdateParty` | `void TownsParty__UpdateParty (Location_o* l, const MethodInfo* method);` |
| `0x1864490` | `.ctor` | `void TownsParty___ctor (TownsParty_o* __this, const MethodInfo* method);` |
| `0x1864498` | `.cctor` | `void TownsParty___cctor (const MethodInfo* method);` |

### `RandomIsland` — 2 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x17e4b38` | `Start` | `void RandomIsland__Start (RandomIsland_o* __this, const MethodInfo* method);` |
| `0x17e4c60` | `.ctor` | `void RandomIsland___ctor (RandomIsland_o* __this, const MethodInfo* method);` |

### `IslandSailor` — 13 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x18e6244` | `Start` | `void IslandSailor__Start (IslandSailor_o* __this, const MethodInfo* method);` |
| `0x18e6264` | `StartYielded` | `System_Collections_IEnumerator_o* IslandSailor__StartYielded (IslandSailor_o* __this, const MethodInfo* method);` |
| `0x18e62f8` | `Move` | `void IslandSailor__Move (IslandSailor_o* __this, UnityEngine_Vector3_o d, const MethodInfo* method);` |
| `0x18e6318` | `MoveYielded` | `System_Collections_IEnumerator_o* IslandSailor__MoveYielded (IslandSailor_o* __this, UnityEngine_Vector3_o d, const MethodInfo* method);` |
| `0x18e63ac` | `UpdateH` | `void IslandSailor__UpdateH (IslandSailor_o* __this, const MethodInfo* method);` |
| `0x18e642c` | `GetH` | `float IslandSailor__GetH (IslandSailor_o* __this, UnityEngine_Vector3_o pos, const MethodInfo* method);` |
| `0x18e6558` | `Restart` | `void IslandSailor__Restart (IslandSailor_o* __this, const MethodInfo* method);` |
| `0x18e6600` | `ClearArrows` | `void IslandSailor__ClearArrows (IslandSailor_o* __this, const MethodInfo* method);` |
| `0x18e6664` | `Dig` | `void IslandSailor__Dig (IslandSailor_o* __this, const MethodInfo* method);` |
| `0x18e6700` | `UpdateDir` | `void IslandSailor__UpdateDir (IslandSailor_o* __this, UnityEngine_Vector3_o d, const MethodInfo* method);` |
| `0x18e6750` | `UpdateArrows` | `void IslandSailor__UpdateArrows (IslandSailor_o* __this, const MethodInfo* method);` |
| `0x18e6938` | `Update` | `void IslandSailor__Update (IslandSailor_o* __this, const MethodInfo* method);` |
| `0x18e69dc` | `.ctor` | `void IslandSailor___ctor (IslandSailor_o* __this, const MethodInfo* method);` |

### `Mission` — 15 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x1910444` | `ClearShips` | `void Mission__ClearShips (Mission_o* __this, const MethodInfo* method);` |
| `0x1910450` | `In` | `bool Mission__In (Mission_o* __this, int32_t a, const MethodInfo* method);` |
| `0x1910460` | `Generate` | `void Mission__Generate (Mission_o* __this, int32_t a, int32_t t, const MethodInfo* method);` |
| `0x1911430` | `GenerateFightForBase` | `void Mission__GenerateFightForBase (Mission_o* __this, const MethodInfo* method);` |
| `0x1911b64` | `GetDescription` | `System_String_o* Mission__GetDescription (Mission_o* __this, const MethodInfo* method);` |
| `0x19140d8` | `PiratesReward` | `int32_t Mission__PiratesReward (Mission_o* __this, const MethodInfo* method);` |
| `0x19141b8` | `StartMission` | `void Mission__StartMission (Mission_o* __this, const MethodInfo* method);` |
| `0x1914580` | `SpawnMissionShips` | `void Mission__SpawnMissionShips (Mission_o* __this, int32_t waveNum, const MethodInfo* method);` |
| `0x191514c` | `StartSideQuestsWave` | `void Mission__StartSideQuestsWave (Mission_o* __this, int32_t num, const MethodInfo* method);` |
| `0x19151dc` | `OnOffsetPositions` | `void Mission__OnOffsetPositions (Mission_o* __this, UnityEngine_Vector3_o offset, const MethodInfo* method);` |
| `0x191520c` | `GetMilitaryColor` | `int32_t Mission__GetMilitaryColor (int32_t party, const MethodInfo* method);` |
| `0x1915234` | `GetSaveString` | `System_String_o* Mission__GetSaveString (Mission_o* __this, const MethodInfo* method);` |
| `0x19153ec` | `LoadFromString` | `void Mission__LoadFromString (Mission_o* __this, System_String_o* str, const MethodInfo* method);` |
| `0x1915554` | `GetMilitaryColor` | `int32_t Mission__GetMilitaryColor (int32_t party, int32_t rand, const MethodInfo* method);` |
| `0x1915594` | `.ctor` | `void Mission___ctor (Mission_o* __this, const MethodInfo* method);` |

### `Mission_UI` — 93 methods

| RVA | Method | Native signature |
|---:|---|---|
| `0x1916630` | `Victory` | `void Mission_UI__Victory (const MethodInfo* method);` |
| `0x1916878` | `EnableMap` | `void Mission_UI__EnableMap (const MethodInfo* method);` |
| `0x1917f10` | `MessageBox` | `void Mission_UI__MessageBox (System_String_o* text, bool yesno, System_Action_bool__o* callback, const MethodInfo* method);` |
| `0x1918894` | `Defeat` | `void Mission_UI__Defeat (const MethodInfo* method);` |
| `0x19198f0` | `HideMap` | `void Mission_UI__HideMap (const MethodInfo* method);` |
| `0x19199a0` | `ShowMap` | `void Mission_UI__ShowMap (const MethodInfo* method);` |
| `0x191b4dc` | `DisableMap` | `void Mission_UI__DisableMap (const MethodInfo* method);` |
| `0x191df74` | `ShowTimeLimit` | `void Mission_UI__ShowTimeLimit (bool show, System_String_o* msg, bool blink, const MethodInfo* method);` |
| `0x191f4f4` | `MessageInfo` | `void Mission_UI__MessageInfo (System_String_o* text, float showtime, bool canBeSkipped, const MethodInfo* method);` |
| `0x191f864` | `MessageBoxNoTranslate` | `void Mission_UI__MessageBoxNoTranslate (System_String_o* text, bool yesno, System_Action_bool__o* callback, const MethodInfo* method);` |
| `0x191f9b8` | `BackFromMissionToBase` | `System_Collections_IEnumerator_o* Mission_UI__BackFromMissionToBase (Mission_UI_o* __this, int32_t result, const MethodInfo* method);` |
| `0x191fa3c` | `ShowRacingInfo` | `void Mission_UI__ShowRacingInfo (bool show, System_String_o* msg, const MethodInfo* method);` |
| `0x1920674` | `ShowRacingScore` | `void Mission_UI__ShowRacingScore (bool show, System_String_o* title, System_String_o* msg, const MethodInfo* method);` |
| `0x1926e34` | `Awake` | `void Mission_UI__Awake (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x1926f0c` | `Instance` | `Mission_UI_o* Mission_UI__Instance (const MethodInfo* method);` |
| `0x1926f54` | `OnEnable` | `void Mission_UI__OnEnable (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x1926fb0` | `Start` | `void Mission_UI__Start (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x1926fd0` | `StartYielded` | `System_Collections_IEnumerator_o* Mission_UI__StartYielded (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x1927044` | `OnDestroy` | `void Mission_UI__OnDestroy (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x1927048` | `Update` | `void Mission_UI__Update (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x19270f4` | `StepChat` | `void Mission_UI__StepChat (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x1927400` | `UpdateMultiplayerFinishWindow` | `void Mission_UI__UpdateMultiplayerFinishWindow (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x192798c` | `ReloadGameLevel` | `void Mission_UI__ReloadGameLevel (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x19279ac` | `LateUpdate` | `void Mission_UI__LateUpdate (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x19279bc` | `UpdateRacingScoreBkg` | `void Mission_UI__UpdateRacingScoreBkg (const MethodInfo* method);` |
| `0x1927e44` | `RestartMission` | `void Mission_UI__RestartMission (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x1927e64` | `RestartMission2` | `System_Collections_IEnumerator_o* Mission_UI__RestartMission2 (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x1927ebc` | `IsClosingGame` | `bool Mission_UI__IsClosingGame (const MethodInfo* method);` |
| `0x1927f10` | `OnClickMultiplayerFinishMission` | `void Mission_UI__OnClickMultiplayerFinishMission (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x192823c` | `OnSwithShowMultiRacingScore` | `void Mission_UI__OnSwithShowMultiRacingScore (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x192824c` | `OnClickMultiplayerFinishRevenge` | `void Mission_UI__OnClickMultiplayerFinishRevenge (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x19282f0` | `OnClickMultiplayerReadyRevenge` | `void Mission_UI__OnClickMultiplayerReadyRevenge (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x1928394` | `OnClickMultiplayerLostShips` | `void Mission_UI__OnClickMultiplayerLostShips (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x19283fc` | `GameCondition_CanShowRewardForViewAds` | `void Mission_UI__GameCondition_CanShowRewardForViewAds (Mission_UI_o* __this, GameConditionResult_o* result, const MethodInfo* method);` |
| `0x192846c` | `OnClickRewardForViewAds` | `void Mission_UI__OnClickRewardForViewAds (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x1928570` | `OnResultRewardForViewAds` | `void Mission_UI__OnResultRewardForViewAds (Mission_UI_o* __this, bool yes, const MethodInfo* method);` |
| `0x192862c` | `RewardVideoAdFinishedCallback` | `void Mission_UI__RewardVideoAdFinishedCallback (Mission_UI_o* __this, bool completed, int32_t type, int32_t param1, int32_t param2, const MethodInfo* method);` |
| `0x1928724` | `GameCondition_CanShowOfferWall` | `void Mission_UI__GameCondition_CanShowOfferWall (Mission_UI_o* __this, GameConditionResult_o* result, const MethodInfo* method);` |
| `0x1928790` | `OnClickShowOfferWall` | `void Mission_UI__OnClickShowOfferWall (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x1928808` | `AddRewardFromIronSrcOfferWall` | `void Mission_UI__AddRewardFromIronSrcOfferWall (int32_t gold, const MethodInfo* method);` |
| `0x19288c0` | `ShowRewardFromIronSrcOfferWall` | `System_Collections_IEnumerator_o* Mission_UI__ShowRewardFromIronSrcOfferWall (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x1928918` | `GameCondition_CanShowFreeBonusItem` | `void Mission_UI__GameCondition_CanShowFreeBonusItem (Mission_UI_o* __this, GameConditionResult_o* result, const MethodInfo* method);` |
| `0x1928a00` | `OnClickMessageFreeBonusItem` | `void Mission_UI__OnClickMessageFreeBonusItem (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x1928a5c` | `ShowIAPFreeBonusItemInfo` | `System_Collections_IEnumerator_o* Mission_UI__ShowIAPFreeBonusItemInfo (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x1928ad0` | `SetVictoryText` | `void Mission_UI__SetVictoryText (System_String_o* t, const MethodInfo* method);` |
| `0x1928b34` | `HideMultiplayerChat` | `void Mission_UI__HideMultiplayerChat (const MethodInfo* method);` |
| `0x1928ca0` | `ShowMultiplayerFinishMissionWindow` | `void Mission_UI__ShowMultiplayerFinishMissionWindow (bool victory, bool draw, const MethodInfo* method);` |
| `0x1929eb8` | `GetMultiplayerFinishMissionWindow` | `UnityEngine_GameObject_o* Mission_UI__GetMultiplayerFinishMissionWindow (const MethodInfo* method);` |
| `0x1929f0c` | `ShowMultiplayerWarningMessage` | `void Mission_UI__ShowMultiplayerWarningMessage (System_String_o* msg, const MethodInfo* method);` |
| `0x192a0d0` | `HideMultiplayerWarningMessage` | `void Mission_UI__HideMultiplayerWarningMessage (const MethodInfo* method);` |
| `0x192a1b0` | `IsMapAvailable` | `bool Mission_UI__IsMapAvailable (const MethodInfo* method);` |
| `0x192a2ac` | `Draw` | `void Mission_UI__Draw (const MethodInfo* method);` |
| `0x192a500` | `MultiplayerLostShips` | `void Mission_UI__MultiplayerLostShips (const MethodInfo* method);` |
| `0x192a6a4` | `MessageBoxNoTranslate2` | `void Mission_UI__MessageBoxNoTranslate2 (Mission_UI_o* __this, System_String_o* text, bool yesno, System_Action_bool__o* callback, bool waitForEmptyScreen, bool hideWindowsToHide, const MethodInfo* method);` |
| `0x192a6dc` | `MessageBoxNoTranslate` | `void Mission_UI__MessageBoxNoTranslate (System_String_o* text, bool yesno, System_Action_bool__o* callback, bool waitForEmptyScreen, bool hideWindowsToHide, const MethodInfo* method);` |
| `0x192a78c` | `MessageBoxNoTranslate3` | `System_Collections_IEnumerator_o* Mission_UI__MessageBoxNoTranslate3 (Mission_UI_o* __this, System_String_o* text, bool yesno, System_Action_bool__o* callback, bool waitForEmptyScreen, bool hideWindowsToHide, bool yesnoreplaced, bool textok, bool textCenter, const MethodInfo* method);` |
| `0x192a874` | `OnClickMessageBoxClose` | `void Mission_UI__OnClickMessageBoxClose (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x192a8b0` | `OnClickMessageBoxYes` | `void Mission_UI__OnClickMessageBoxYes (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x192a8ec` | `OnClickMessageBoxNo` | `void Mission_UI__OnClickMessageBoxNo (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x192a928` | `OnClickInfoMessage` | `void Mission_UI__OnClickInfoMessage (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x192a9cc` | `OnShowMultiplayerChat` | `void Mission_UI__OnShowMultiplayerChat (Mission_UI_o* __this, int32_t fromFinishMissionWindow, const MethodInfo* method);` |
| `0x192abcc` | `IsShowChatOnScreen` | `bool Mission_UI__IsShowChatOnScreen (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x192abd4` | `SetShowChatOnScreen` | `void Mission_UI__SetShowChatOnScreen (Mission_UI_o* __this, bool on, const MethodInfo* method);` |
| `0x192abdc` | `OnReceivedMultiplayerChat` | `void Mission_UI__OnReceivedMultiplayerChat (System_String_o* chat, bool teamOnly, const MethodInfo* method);` |
| `0x192b0b8` | `FillChatLines` | `void Mission_UI__FillChatLines (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x192b3dc` | `GameCondition_CanShowScreenshotButton` | `void Mission_UI__GameCondition_CanShowScreenshotButton (Mission_UI_o* __this, GameConditionResult_o* result, const MethodInfo* method);` |
| `0x192b498` | `GameCondition_CanShowGiftGiver` | `void Mission_UI__GameCondition_CanShowGiftGiver (Mission_UI_o* __this, GameConditionResult_o* result, const MethodInfo* method);` |
| `0x192b514` | `GameCondition_CanShowNoGiftGiverInfo` | `void Mission_UI__GameCondition_CanShowNoGiftGiverInfo (Mission_UI_o* __this, GameConditionResult_o* result, const MethodInfo* method);` |
| `0x192b590` | `GameCondition_CanShowJobButton` | `void Mission_UI__GameCondition_CanShowJobButton (Mission_UI_o* __this, GameConditionResult_o* result, const MethodInfo* method);` |
| `0x192b638` | `GameCondition_CanShowTavernButton` | `void Mission_UI__GameCondition_CanShowTavernButton (Mission_UI_o* __this, GameConditionResult_o* result, const MethodInfo* method);` |
| `0x192b6e0` | `GameCondition_CanShowWindowCustomColorFX` | `void Mission_UI__GameCondition_CanShowWindowCustomColorFX (Mission_UI_o* __this, GameConditionResult_o* result, const MethodInfo* method);` |
| `0x192b750` | `GameCondition_CanShowWindowCustomColorFXInScreenshotButton` | `void Mission_UI__GameCondition_CanShowWindowCustomColorFXInScreenshotButton (Mission_UI_o* __this, GameConditionResult_o* result, const MethodInfo* method);` |
| `0x192b808` | `GameCondition_IsShowUITips` | `void Mission_UI__GameCondition_IsShowUITips (Mission_UI_o* __this, GameConditionResult_o* result, const MethodInfo* method);` |
| `0x192b878` | `OnDeleteSave` | `void Mission_UI__OnDeleteSave (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x192b910` | `OnDeleteSaveConfirm1` | `void Mission_UI__OnDeleteSaveConfirm1 (Mission_UI_o* __this, bool yes, const MethodInfo* method);` |
| `0x192ba2c` | `OnDeleteSaveConfirm2` | `void Mission_UI__OnDeleteSaveConfirm2 (Mission_UI_o* __this, bool yes, const MethodInfo* method);` |
| `0x192baf8` | `OnShowFreeCameraHelpTouch` | `void Mission_UI__OnShowFreeCameraHelpTouch (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x192bb74` | `OnShowFreeCameraHelpKbd` | `void Mission_UI__OnShowFreeCameraHelpKbd (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x192bbf0` | `ShowIAPShopCallback` | `void Mission_UI__ShowIAPShopCallback (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x192bc18` | `ShowIAPShopCallbackB` | `void Mission_UI__ShowIAPShopCallbackB (Mission_UI_o* __this, bool ret, const MethodInfo* method);` |
| `0x192bc1c` | `StartMulti` | `void Mission_UI__StartMulti (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x192bc3c` | `StartMultiYielded` | `System_Collections_IEnumerator_o* Mission_UI__StartMultiYielded (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x192bcb0` | `ReloadGameLevel2` | `System_Collections_IEnumerator_o* Mission_UI__ReloadGameLevel2 (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x192bd08` | `ReloadGameLevelAFterDialogs` | `void Mission_UI__ReloadGameLevelAFterDialogs (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x192bd14` | `DockInLocation` | `void Mission_UI__DockInLocation (Mission_UI_o* __this, bool treasureIsland, Location_o* location, const MethodInfo* method);` |
| `0x192bd34` | `DockInLocation2` | `System_Collections_IEnumerator_o* Mission_UI__DockInLocation2 (Mission_UI_o* __this, bool treasureIsland, Location_o* location, const MethodInfo* method);` |
| `0x192bdd0` | `OnManageUnityPrivacy` | `void Mission_UI__OnManageUnityPrivacy (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x192bf08` | `ShowAdsConsentWindow` | `void Mission_UI__ShowAdsConsentWindow (Mission_UI_o* __this, const MethodInfo* method);` |
| `0x192bf58` | `GameCondition_IsInappsForGold` | `void Mission_UI__GameCondition_IsInappsForGold (Mission_UI_o* __this, GameConditionResult_o* result, const MethodInfo* method);` |
| `0x192bfc0` | `GameCondition_IsInappsForMoney` | `void Mission_UI__GameCondition_IsInappsForMoney (Mission_UI_o* __this, GameConditionResult_o* result, const MethodInfo* method);` |
| `0x192c02c` | `GameCondition_CanShowEditAdsConsentWindow` | `void Mission_UI__GameCondition_CanShowEditAdsConsentWindow (Mission_UI_o* __this, GameConditionResult_o* result, const MethodInfo* method);` |
| `0x192c0a4` | `GameCondition_CanShowPCAccelerometer` | `void Mission_UI__GameCondition_CanShowPCAccelerometer (Mission_UI_o* __this, GameConditionResult_o* result, const MethodInfo* method);` |
| `0x192c12c` | `.ctor` | `void Mission_UI___ctor (Mission_UI_o* __this, const MethodInfo* method);` |

## Autonomous ship AI: behavioral state machine

| Method | RVA | What the metadata/signature establishes |
|---|---:|---|
| `SetBehaviour(int)` | `0x18062c4` | Entry point for changing AI behavior; enum values require native validation before naming.
| `CheckTarget()` | `0x1806af8` | Coroutine that periodically acquires/refreshes a target.
| `CheckDistanceFromStartPoint()` | `0x1806a64` | Coroutine for checking return distance from a start point.
| `CheckEscape()` | `0x1806404` | Escape-related coroutine.
| `BehaviourFollowAndAvoid(bool)` | `0x1806470` | Enables/disables follow-and-avoid behavior.
| `CheckCollision()` | `0x180647c` | Collision-check coroutine.
| `CastFire(int)` | `0x1806510` | Tests whether a firing direction is clear/valid.
| `StartFight()` / `EndFight()` | `0x1806bb4` / `0x1806bc0` | Fight lifecycle transitions.
| `IsOnDuty()` | `0x1806bc8` | Duty/active-state predicate.
| `Update()` | `0x1806d18` | Per-frame AI update entry point.
| `SailBackToStartPoint()` | `0x1808140` | Computes/initiates return navigation.
| `Fire(int)` | `0x1808418` | AI firing entry point.

Previously validated native details: `ShipAI` stores target at object offset `0x20`, ship at `0x28`, type at `0x30`, readiness at `0x34`, follow/avoid flags at `0x44/0x48`, fort avoidance at `0x50`, start point at `0x68`, attack distance at `0x70`, return-to-start flag at `0x74`, and boarding-fight flag at `0x75`. `SetBehaviour` has special handling for behavior values 3 and 6; value 6 starts `CheckEscape` and normalizes the stored type. `CheckTarget` has a special path for type 5 and otherwise queries `ShipsManager.FindNearestShipEnemyParty`; it waits a randomized 2–5 seconds between checks. These observations are from the original native disassembly, not inferred from the keyword index.

## World population and ship target selection

- `OpenWorldGenerator.CheckShips` and `CheckPlayerShips` are explicit world-level population/maintenance entry points; `OtherShip(index)` is a separate ship-processing path.
- `ShipsManager` owns registration/removal and exposes party filtering, enemy counting, alive-enemy checks, nearest-enemy selection, directional selection, boarding selection, fight selection and AI-fight selection.
- `FindNearestShipEnemyParty` (`0x184474c`) filters by party/enemy relationship and candidate state before distance comparison.
- `FindShipToAIFight` (`0x184704c`) is not merely nearest-neighbor selection: prior native analysis observed party exclusions, liveness checks, world positions, forward vectors and ship-size constraints.
- `ShipAI.CastFire` uses a physics line/sphere query path; the AI firing route eventually reaches the ship/battery firing implementation documented in the combat subsystem.

## What is established vs. what is not

**Established from metadata/native evidence:** class and method inventory, native RVAs, method signatures, coroutine entry points, known object offsets, and the validated AI target-selection/behavior details stated above.

**Not yet established:** exact enum labels for every AI behavior value; all field meanings in the world generator and map classes; all probability constants and spawn distributions; exact ownership/economy effects of every town; complete weather model; all side-quest selection weights; and a verified native call graph for every method in this subsystem.

Those unresolved items are not silently filled with guesses. A subsystem is only marked complete after its methods and data structures have been inspected, native branches/calls have been traced, and relevant assets/prefabs have been cross-checked.

**Inventory result:** 552 method records across 24 present game classes. Counts are exact for this declared class set; no category-overlap arithmetic is used.