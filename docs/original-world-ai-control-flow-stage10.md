# The Pirate: Caribbean Hunt — world/AI native control-flow audit (stage 10)

- Parsed methods: **162**
- ARM64 instructions: **21,928**
- Direct BL call instructions: **2,918**
- Branch instructions: **2,934**
- Exact selected-method call edges: **110**

Static counts from original ARM64 disassembly. Direct edges are only BL targets exactly matching a selected method RVA; indirect virtual/interface calls and Unity/runtime methods are excluded.

## Largest native bodies

| Method | RVA | Instructions | Calls | Branches |
|---|---:|---:|---:|---:|
| `Map$$FillMap` | `0x1905380` | 1536 | 213 | 217 |
| `Map$$FillShipsList` | `0x1907fd8` | 1314 | 214 | 195 |
| `ShipAI$$Update` | `0x1806d18` | 1290 | 137 | 211 |
| `OpenWorldGenerator$$Update` | `0x17b3654` | 831 | 119 | 92 |
| `OpenWorldGenerator$$OtherShip` | `0x17b45fc` | 633 | 99 | 53 |
| `OpenWorldGenerator$$GenerateTreasureIsland` | `0x17b2cec` | 534 | 77 | 70 |
| `Map$$InitLocations` | `0x190769c` | 518 | 69 | 94 |
| `OpenWorldGenerator$$GenerateTown` | `0x17b20dc` | 463 | 69 | 56 |
| `Map$$ShowShipOnIndependentMissionDescription` | `0x190dde4` | 390 | 71 | 46 |
| `Map$$StepScrollShipsList` | `0x19049a4` | 389 | 53 | 54 |
| `OpenWorldGenerator$$GenerateReef` | `0x17b4fe0` | 360 | 49 | 54 |
| `Map$$GetFreeMissionLocationBetween` | `0x190bcd4` | 352 | 38 | 55 |
| `Map$$SelectRandomTreasureIsland` | `0x190c5c4` | 349 | 49 | 50 |
| `Map$$PrepareShipsList` | `0x190d1d8` | 348 | 39 | 72 |
| `ShipAI$$CastFire` | `0x1806510` | 341 | 49 | 43 |
| `OpenWorldGenerator$$GenerateIslandLocation` | `0x17b2818` | 309 | 44 | 35 |
| `OpenWorldGenerator$$Generate` | `0x17b17e4` | 272 | 44 | 12 |
| `OpenWorldGenerator$$Awake` | `0x17b13d0` | 261 | 47 | 15 |
| `OpenWorldGenerator$$CheckPlayerShips` | `0x17b5858` | 243 | 39 | 32 |
| `Map$$FindNearestAvailableTownOrBaseToPlayerPosition` | `0x1909820` | 224 | 27 | 30 |
| `Map$$GetJobTown` | `0x190b428` | 222 | 26 | 38 |
| `Map$$OnClickShipsListShip` | `0x190da6c` | 222 | 33 | 33 |
| `Map$$FindNearestLocationToPlayerPosition` | `0x19094d8` | 210 | 26 | 28 |
| `Map$$GetPlayerDistanceInMilesToTreasureIsland` | `0x190ccfc` | 201 | 29 | 26 |
| `ShipsManager$$FindBaseFortTarget` | `0x1846568` | 198 | 18 | 22 |
| `OpenWorldGenerator$$GetFreeRandomPointAround` | `0x17b1c24` | 195 | 9 | 21 |
| `ShipsManager$$FindFortTarget` | `0x1846264` | 193 | 19 | 22 |
| `ShipsManager$$FindNearestShipEnemyParty` | `0x184474c` | 186 | 22 | 25 |
| `OpenWorldGenerator$$TryCreateAtAngle` | `0x17b5f5c` | 185 | 24 | 16 |
| `OpenWorldGenerator$$CheckShips` | `0x17b5580` | 182 | 22 | 21 |
| `ShipAI$$SailBackToStartPoint` | `0x1808140` | 182 | 19 | 19 |
| `ShipsManager$$Add` | `0x1843ca8` | 175 | 22 | 31 |
| `OpenWorldGenerator$$GenerateWreck` | `0x17b4350` | 171 | 28 | 25 |
| `ShipsManager$$FindShipToFight` | `0x1846da8` | 169 | 23 | 25 |
| `ShipsManager$$FindShipToAIFight` | `0x184704c` | 169 | 23 | 25 |

## Direct internal call edges

| Caller | Callee | BL sites |
|---|---|---:|
| `OpenWorldGenerator$$Generate` | `Map$$GetLocationPos` | 4 |
| `OpenWorldGenerator$$GenerateTreasureIsland` | `Map$$GetLocationPos` | 4 |
| `OpenWorldGenerator$$TryCreateAtAngle` | `OpenWorldGenerator$$IsPointOnIsland` | 4 |
| `ShipAI$$Update` | `ShipAI$$CastFire` | 4 |
| `OpenWorldGenerator$$Update` | `OpenWorldGenerator$$OtherShip` | 3 |
| `Map$$FillMap` | `Map$$GetLocation` | 2 |
| `Map$$GetDistanceInMiles` | `Map$$GetLocation` | 2 |
| `Map$$GetFreeMissionLocationBetween` | `Map$$GetLocation` | 2 |
| `Map$$GetLocationPos` | `Map$$GetLocation` | 2 |
| `Map$$OnClickShipsListSwitchShowPortShips` | `Map$$FillShipsList` | 2 |
| `Map$$SelectRandomTreasureIsland` | `Map$$GetDistanceInMilesFlt` | 2 |
| `OpenWorldGenerator$$GenerateIslandLocation` | `Map$$GetLocationPos` | 2 |
| `OpenWorldGenerator$$GenerateTown` | `Map$$GetLocationPos` | 2 |
| `OpenWorldGenerator$$GenerateTreasureIsland` | `Map$$FindTreasureIslandById` | 2 |
| `OpenWorldGenerator$$GenerateWreck` | `OpenWorldGenerator$$TryCreateAtAngle` | 2 |
| `OpenWorldGenerator$$Update` | `OpenWorldGenerator$$GetFreeRandomPointAround` | 2 |
| `ShipAI$$Update` | `ShipAI$$Fire` | 2 |
| `Map$$AttackTown` | `Map$$LoadSceneSeaFade` | 1 |
| `Map$$FillMap` | `Map$$CenterOnLocationAfterOpen2` | 1 |
| `Map$$FillMap` | `Map$$InitLocations` | 1 |
| `Map$$FillMap` | `Map$$ScrollInit` | 1 |
| `Map$$FillShipsList` | `Map$$GetLocation` | 1 |
| `Map$$FillShipsList` | `Map$$PrepareShipsList` | 1 |
| `Map$$FindNearestAvailableTownOrBaseToPlayerPosition` | `Map$$GetLocation` | 1 |
| `Map$$FindNearestAvailableTownOrBaseToPlayerPosition` | `OpenWorldGenerator$$GetPlayerMapOffset` | 1 |
| `Map$$FindNearestLocationToPlayerPosition` | `Map$$GetLocation` | 1 |
| `Map$$FindNearestLocationToPlayerPosition` | `OpenWorldGenerator$$GetPlayerMapOffset` | 1 |
| `Map$$GetFreeMissionLocationAround` | `Map$$GetDistanceInMiles` | 1 |
| `Map$$GetJobAttackTown` | `Map$$GetLocation` | 1 |
| `Map$$GetJobProtectTown` | `Map$$GetLocation` | 1 |
| `Map$$GetJobTown` | `Map$$GetDistanceInMiles` | 1 |
| `Map$$GetJobTown` | `Map$$GetLocation` | 1 |
| `Map$$GetMissionLocationAround` | `Map$$GetDistanceInMiles` | 1 |
| `Map$$GetPlayerDistanceInMilesToTreasureIsland` | `Map$$FindTreasureIslandById` | 1 |
| `Map$$GetPlayerDistanceInMilesToTreasureIsland` | `Map$$GetLocation` | 1 |
| `Map$$GetPlayerDistanceInMilesToTreasureIsland` | `OpenWorldGenerator$$GetPlayerMapOffset` | 1 |
| `Map$$IsValidTreasureIsland` | `Map$$FindTreasureIslandById` | 1 |
| `Map$$IsValidTreasureIsland` | `Map$$GetDistanceInMilesFlt` | 1 |
| `Map$$IsValidTreasureIsland` | `Map$$GetLocation` | 1 |
| `Map$$OnClickShipsListShip` | `Map$$CenterOnLocation` | 1 |
| `Map$$OnClickShipsListShip` | `Map$$GetLocation` | 1 |
| `Map$$OnEnable` | `Map$$ShowDescriptionWindow` | 1 |
| `Map$$RememberRandomTreasureIslandBeforeEnterIsland` | `Map$$SelectRandomTreasureIsland` | 1 |
| `Map$$SelectClosestTreasureIsland` | `Map$$GetDistanceInMilesFlt` | 1 |
| `Map$$SelectClosestTreasureIsland` | `Map$$GetLocation` | 1 |
| `Map$$SelectRandomTreasureIsland` | `Map$$GetLocation` | 1 |
| `Map$$SelectRandomTreasureIsland` | `OpenWorldGenerator$$GetPlayerMapOffset` | 1 |
| `Map$$SetSail` | `Map$$LoadSceneSeaFade` | 1 |
| `Map$$ShowShipOnIndependentMissionDescription` | `Map$$GetLocation` | 1 |
| `Map$$ShowShipOnIndependentMissionDescription` | `Map$$ShowDescriptionWindow` | 1 |
| `Map$$StartOpenWorld` | `Map$$LoadSceneSeaFade` | 1 |
| `Map$$StepScrollShipsList` | `Map$$FillShipsList` | 1 |
| `Map$$StepScrollShipsList` | `Map$$OnClickShipsListNext` | 1 |
| `Map$$SwitchToTown` | `Map$$LoadSceneSeaFade` | 1 |
| `MissionManagerNew$$AddMission` | `MissionManagerNew$$Rummors` | 1 |
| `MissionManagerNew$$Start` | `MissionManagerNew$$StartYielded` | 1 |
| `OpenWorldGenerator$$Awake` | `OpenWorldGenerator$$Generate` | 1 |
| `OpenWorldGenerator$$Awake` | `OpenWorldGenerator$$GetFreeRandomPointAround` | 1 |
| `OpenWorldGenerator$$Awake` | `OpenWorldGenerator$$JobEscort` | 1 |
| `OpenWorldGenerator$$Awake` | `OpenWorldGenerator$$JobSideQuestEscort` | 1 |
| `OpenWorldGenerator$$CheckPlayerShips` | `Map$$FindNearestAvailableTownOrBaseToPlayerPosition` | 1 |
| `OpenWorldGenerator$$CheckShips` | `OpenWorldGenerator$$IsPointOnIsland` | 1 |
| `OpenWorldGenerator$$Generate` | `OpenWorld$$PositionFromLocation` | 1 |
| `OpenWorldGenerator$$Generate` | `OpenWorldGenerator$$GenerateIslandLocation` | 1 |
| `OpenWorldGenerator$$Generate` | `OpenWorldGenerator$$GenerateTown` | 1 |
| `OpenWorldGenerator$$Generate` | `OpenWorldGenerator$$GenerateTreasureIsland` | 1 |
| `OpenWorldGenerator$$GenerateIslandLocation` | `Map$$FindNearestLocationToPlayerPosition` | 1 |
| `OpenWorldGenerator$$GenerateIslandLocation` | `Map$$GetLocation` | 1 |
| `OpenWorldGenerator$$GenerateReef` | `OpenWorldGenerator$$GetFreeRandomPointAround` | 1 |
| `OpenWorldGenerator$$GenerateTown` | `Map$$FindNearestLocationToPlayerPosition` | 1 |
| `OpenWorldGenerator$$GenerateTown` | `Map$$GetLocation` | 1 |
| `OpenWorldGenerator$$OtherShip` | `OpenWorldGenerator$$GetFreeRandomPointAround` | 1 |
| `OpenWorldGenerator$$TryCreateAtAngle` | `OpenWorldGenerator$$CreateWreck` | 1 |
| `OpenWorldGenerator$$Update` | `OpenWorldGenerator$$CheckShips` | 1 |
| `OpenWorldGenerator$$Update` | `OpenWorldGenerator$$Generate` | 1 |
| `OpenWorldGenerator$$Update` | `OpenWorldGenerator$$GenerateReef` | 1 |
| `OpenWorldGenerator$$Update` | `OpenWorldGenerator$$GenerateWreck` | 1 |
| `ShipAI$$SetBehaviour` | `ShipAI$$CheckEscape` | 1 |
| `ShipAI$$Start` | `ShipAI$$StartYielded` | 1 |
| `ShipAI$$Update` | `ShipAI$$IsOnDuty` | 1 |
| `ShipAI$$Update` | `ShipAI$$SailBackToStartPoint` | 1 |
| `ShipsManager$$RemovePartyShips` | `ShipsManager$$Remove` | 1 |
| `ShipsManager$$Start` | `ShipsManager$$StartYielded` | 1 |
| `Weather$$Start` | `Weather$$StartYielded` | 1 |

## Per-method metrics

| Method | RVA | Instructions | Calls | Branches | Internal callees |
|---|---:|---:|---:|---:|---:|
| `OpenWorld$$PositionFromLocation` | `0x17b1134` | 22 | 2 | 2 | — |
| `OpenWorld$$Initialize` | `0x17b118c` | 113 | 12 | 8 | — |
| `OpenWorld$$Active` | `0x17b1350` | 30 | 3 | 2 | — |
| `OpenWorldGenerator$$Awake` | `0x17b13d0` | 261 | 47 | 15 | `OpenWorldGenerator$$Generate`, `OpenWorldGenerator$$GetFreeRandomPointAround`, `OpenWorldGenerator$$JobEscort`, `OpenWorldGenerator$$JobSideQuestEscort` |
| `OpenWorldGenerator$$Generate` | `0x17b17e4` | 272 | 44 | 12 | `Map$$GetLocationPos`, `OpenWorld$$PositionFromLocation`, `OpenWorldGenerator$$GenerateIslandLocation`, `OpenWorldGenerator$$GenerateTown`, `OpenWorldGenerator$$GenerateTreasureIsland` |
| `OpenWorldGenerator$$GetFreeRandomPointAround` | `0x17b1c24` | 195 | 9 | 21 | — |
| `OpenWorldGenerator$$JobEscort` | `0x17b1f30` | 22 | 3 | 1 | — |
| `OpenWorldGenerator$$JobSideQuestEscort` | `0x17b1f88` | 29 | 5 | 2 | — |
| `OpenWorldGenerator$$SetPrevTreasureIslandId` | `0x17b1ffc` | 23 | 2 | 2 | — |
| `OpenWorldGenerator$$OnEnable` | `0x17b2058` | 33 | 4 | 3 | — |
| `OpenWorldGenerator$$GenerateTown` | `0x17b20dc` | 463 | 69 | 56 | `Map$$FindNearestLocationToPlayerPosition`, `Map$$GetLocation`, `Map$$GetLocationPos` |
| `OpenWorldGenerator$$GenerateIslandLocation` | `0x17b2818` | 309 | 44 | 35 | `Map$$FindNearestLocationToPlayerPosition`, `Map$$GetLocation`, `Map$$GetLocationPos` |
| `OpenWorldGenerator$$GenerateTreasureIsland` | `0x17b2cec` | 534 | 77 | 70 | `Map$$FindTreasureIslandById`, `Map$$GetLocationPos` |
| `OpenWorldGenerator$$GetPlayerMapOffset` | `0x17b3544` | 68 | 8 | 7 | — |
| `OpenWorldGenerator$$Update` | `0x17b3654` | 831 | 119 | 92 | `OpenWorldGenerator$$CheckShips`, `OpenWorldGenerator$$Generate`, `OpenWorldGenerator$$GenerateReef`, `OpenWorldGenerator$$GenerateWreck`, `OpenWorldGenerator$$GetFreeRandomPointAround`, `OpenWorldGenerator$$OtherShip` |
| `OpenWorldGenerator$$GenerateWreck` | `0x17b4350` | 171 | 28 | 25 | `OpenWorldGenerator$$TryCreateAtAngle` |
| `OpenWorldGenerator$$OtherShip` | `0x17b45fc` | 633 | 99 | 53 | `OpenWorldGenerator$$GetFreeRandomPointAround` |
| `OpenWorldGenerator$$GenerateReef` | `0x17b4fe0` | 360 | 49 | 54 | `OpenWorldGenerator$$GetFreeRandomPointAround` |
| `OpenWorldGenerator$$CheckShips` | `0x17b5580` | 182 | 22 | 21 | `OpenWorldGenerator$$IsPointOnIsland` |
| `OpenWorldGenerator$$CheckPlayerShips` | `0x17b5858` | 243 | 39 | 32 | `Map$$FindNearestAvailableTownOrBaseToPlayerPosition` |
| `OpenWorldGenerator$$GetRandomPointAround` | `0x17b5c24` | 91 | 7 | 4 | — |
| `OpenWorldGenerator$$IsPointOnIsland` | `0x17b5d90` | 115 | 17 | 9 | — |
| `OpenWorldGenerator$$TryCreateAtAngle` | `0x17b5f5c` | 185 | 24 | 16 | `OpenWorldGenerator$$CreateWreck`, `OpenWorldGenerator$$IsPointOnIsland` |
| `OpenWorldGenerator$$CreateWreck` | `0x17b6240` | 145 | 19 | 12 | — |
| `ShipAI$$Awake` | `0x18060cc` | 39 | 7 | 3 | — |
| `ShipAI$$Start` | `0x1806168` | 8 | 1 | 0 | `ShipAI$$StartYielded` |
| `ShipAI$$StartYielded` | `0x1806188` | 27 | 4 | 1 | — |
| `ShipAI$$OnDisable` | `0x180621c` | 42 | 6 | 5 | — |
| `ShipAI$$SetBehaviour` | `0x18062c4` | 80 | 9 | 14 | `ShipAI$$CheckEscape` |
| `ShipAI$$CheckEscape` | `0x1806404` | 27 | 4 | 1 | — |
| `ShipAI$$BehaviourFollowAndAvoid` | `0x1806470` | 3 | 0 | 0 | — |
| `ShipAI$$CheckCollision` | `0x180647c` | 27 | 4 | 1 | — |
| `ShipAI$$CastFire` | `0x1806510` | 341 | 49 | 43 | — |
| `ShipAI$$CheckDistanceFromStartPoint` | `0x1806a64` | 27 | 4 | 1 | — |
| `ShipAI$$CheckTarget` | `0x1806af8` | 27 | 4 | 1 | — |
| `ShipAI$$StartFight` | `0x1806bb4` | 3 | 0 | 0 | — |
| `ShipAI$$EndFight` | `0x1806bc0` | 2 | 0 | 0 | — |
| `ShipAI$$IsOnDuty` | `0x1806bc8` | 84 | 11 | 14 | — |
| `ShipAI$$Update` | `0x1806d18` | 1290 | 137 | 211 | `ShipAI$$CastFire`, `ShipAI$$Fire`, `ShipAI$$IsOnDuty`, `ShipAI$$SailBackToStartPoint` |
| `ShipAI$$SailBackToStartPoint` | `0x1808140` | 182 | 19 | 19 | — |
| `ShipAI$$Fire` | `0x1808418` | 101 | 12 | 19 | — |
| `ShipAI$$OnHitGround` | `0x18085ac` | 1 | 0 | 0 | — |
| `ShipAI$$PlayerAIChooseAmmo` | `0x18085b0` | 1 | 0 | 0 | — |
| `ShipsManager$$Awake` | `0x1843960` | 47 | 6 | 2 | — |
| `ShipsManager$$Start` | `0x1843a1c` | 8 | 1 | 0 | `ShipsManager$$StartYielded` |
| `ShipsManager$$StartYielded` | `0x1843a3c` | 22 | 3 | 1 | — |
| `ShipsManager$$GetShips` | `0x1843abc` | 22 | 2 | 2 | — |
| `ShipsManager$$SpawnShip` | `0x1843b14` | 55 | 8 | 4 | — |
| `ShipsManager$$OnShipSetFireAfterCrewDied` | `0x1843bf0` | 24 | 2 | 2 | — |
| `ShipsManager$$GetCountOfShipSetFireAfterCrewDied` | `0x1843c50` | 22 | 2 | 2 | — |
| `ShipsManager$$Add` | `0x1843ca8` | 175 | 22 | 31 | — |
| `ShipsManager$$Remove` | `0x1843f64` | 90 | 12 | 13 | — |
| `ShipsManager$$GetAllShips` | `0x18440cc` | 30 | 3 | 4 | — |
| `ShipsManager$$GetAllShipsOfParty` | `0x1844144` | 144 | 17 | 24 | — |
| `ShipsManager$$GetAllNonNetPlayerShips` | `0x1844384` | 166 | 22 | 26 | — |
| `ShipsManager$$GetNumberShipsOfPartyRange` | `0x184461c` | 76 | 8 | 11 | — |
| `ShipsManager$$FindNearestShipEnemyParty` | `0x184474c` | 186 | 22 | 25 | — |
| `ShipsManager$$FindNearestShip` | `0x1844a34` | 88 | 9 | 11 | — |
| `ShipsManager$$CanOpenMap` | `0x1844b94` | 157 | 19 | 27 | — |
| `ShipsManager$$GetWhiteFlagShipInDist` | `0x1844e08` | 109 | 13 | 16 | — |
| `ShipsManager$$IsEnemyShip` | `0x1844fbc` | 95 | 11 | 15 | — |
| `ShipsManager$$IsEnemyShip` | `0x1845138` | 125 | 13 | 22 | — |
| `ShipsManager$$CountEnemyShips` | `0x184532c` | 126 | 13 | 22 | — |
| `ShipsManager$$CountEnemyShips` | `0x1845524` | 96 | 11 | 15 | — |
| `ShipsManager$$IsAliveEnemyWhiteFlagShip` | `0x18456a4` | 118 | 15 | 19 | — |
| `ShipsManager$$CountAliveEnemyWhiteFlagOrCapturedShips` | `0x184587c` | 123 | 15 | 21 | — |
| `ShipsManager$$IsEnemyShipInArea` | `0x1845a68` | 88 | 11 | 15 | — |
| `ShipsManager$$RemovePartyShips` | `0x1845bc8` | 152 | 23 | 19 | `ShipsManager$$Remove` |
| `ShipsManager$$GetNumberOfPartyShips` | `0x1845e28` | 94 | 11 | 16 | — |
| `ShipsManager$$GetNumberOfNonNetPlayerShips` | `0x1845fa0` | 104 | 14 | 17 | — |
| `ShipsManager$$FindMultiplayerShip` | `0x1846140` | 73 | 7 | 13 | — |
| `ShipsManager$$FindFortTarget` | `0x1846264` | 193 | 19 | 22 | — |
| `ShipsManager$$FindBaseFortTarget` | `0x1846568` | 198 | 18 | 22 | — |
| `ShipsManager$$FindNearestShipInDirection` | `0x1846880` | 164 | 16 | 19 | — |
| `ShipsManager$$FindShipToBoard` | `0x1846b10` | 23 | 2 | 2 | — |
| `ShipsManager$$FindShipToBoard` | `0x1846b6c` | 143 | 16 | 22 | — |
| `ShipsManager$$FindShipToFight` | `0x1846da8` | 169 | 23 | 25 | — |
| `ShipsManager$$FindShipToAIFight` | `0x184704c` | 169 | 23 | 25 | — |
| `ShipsManager$$FindMultiplayerBarrel` | `0x18472f0` | 101 | 13 | 14 | — |
| `ShipsManager$$IsBarrelInDist` | `0x1847484` | 112 | 21 | 9 | — |
| `ShipsManager$$AddBarrel` | `0x1847644` | 53 | 4 | 5 | — |
| `ShipsManager$$RemoveBarrel` | `0x1847718` | 87 | 13 | 10 | — |
| `ShipsManager$$AddCargoPickup` | `0x1847874` | 53 | 4 | 5 | — |
| `ShipsManager$$RemoveCargoPickup` | `0x1847948` | 87 | 13 | 10 | — |
| `ShipsManager$$FindMultiplayerCargoPickup` | `0x1847aa4` | 101 | 13 | 14 | — |
| `ShipsManager$$RecreateCargoPickups` | `0x1847c38` | 74 | 13 | 13 | — |
| `Weather$$SetStorm` | `0x1885a7c` | 37 | 3 | 3 | — |
| `Weather$$Awake` | `0x1885b10` | 110 | 11 | 8 | — |
| `Weather$$Start` | `0x1885cc8` | 8 | 1 | 0 | `Weather$$StartYielded` |
| `Weather$$StartYielded` | `0x1885ce8` | 27 | 4 | 1 | — |
| `Weather$$SetWindDirection` | `0x1885d7c` | 76 | 11 | 10 | — |
| `Weather$$ChangeWind` | `0x1885eac` | 27 | 4 | 1 | — |
| `Weather$$OnMultiplayerChangeWeatherWind` | `0x1885f40` | 52 | 7 | 6 | — |
| `Weather$$Update` | `0x1886010` | 123 | 17 | 10 | — |
| `Map$$GetLocation` | `0x1900e78` | 72 | 9 | 12 | — |
| `Map$$Start` | `0x1904964` | 15 | 3 | 2 | — |
| `Map$$Update` | `0x19049a0` | 1 | 0 | 0 | — |
| `Map$$StepScrollShipsList` | `0x19049a4` | 389 | 53 | 54 | `Map$$FillShipsList`, `Map$$OnClickShipsListNext` |
| `Map$$OnDestroy` | `0x1904fb8` | 66 | 10 | 5 | — |
| `Map$$OnEnable` | `0x19050c0` | 144 | 27 | 24 | `Map$$ShowDescriptionWindow` |
| `Map$$ShowDescriptionWindow` | `0x1905300` | 32 | 4 | 6 | — |
| `Map$$FillMap` | `0x1905380` | 1536 | 213 | 217 | `Map$$CenterOnLocationAfterOpen2`, `Map$$GetLocation`, `Map$$InitLocations`, `Map$$ScrollInit` |
| `Map$$InitLocations` | `0x190769c` | 518 | 69 | 94 | — |
| `Map$$ScrollInit` | `0x1907eb4` | 39 | 6 | 1 | — |
| `Map$$CenterOnLocationAfterOpen2` | `0x1907f50` | 34 | 5 | 1 | — |
| `Map$$FillShipsList` | `0x1907fd8` | 1314 | 214 | 195 | `Map$$GetLocation`, `Map$$PrepareShipsList` |
| `Map$$GetScrollScale` | `0x1909460` | 30 | 4 | 5 | — |
| `Map$$FindNearestLocationToPlayerPosition` | `0x19094d8` | 210 | 26 | 28 | `Map$$GetLocation`, `OpenWorldGenerator$$GetPlayerMapOffset` |
| `Map$$FindNearestAvailableTownOrBaseToPlayerPosition` | `0x1909820` | 224 | 27 | 30 | `Map$$GetLocation`, `OpenWorldGenerator$$GetPlayerMapOffset` |
| `Map$$CenterOnLocationAfterOpen` | `0x1909ba0` | 52 | 7 | 8 | — |
| `Map$$CenterOnLocation` | `0x1909c98` | 37 | 6 | 5 | — |
| `Map$$OnDisable` | `0x1909d54` | 127 | 20 | 19 | — |
| `Map$$StartOpenWorld` | `0x1909f50` | 12 | 1 | 1 | `Map$$LoadSceneSeaFade` |
| `Map$$LoadSceneSeaFade` | `0x1909f80` | 31 | 4 | 1 | — |
| `Map$$SetSail` | `0x1909ffc` | 12 | 1 | 1 | `Map$$LoadSceneSeaFade` |
| `Map$$AttackTown` | `0x190a02c` | 12 | 1 | 1 | `Map$$LoadSceneSeaFade` |
| `Map$$SwitchToTown` | `0x190a05c` | 12 | 1 | 1 | `Map$$LoadSceneSeaFade` |
| `Map$$IsBusy` | `0x190a08c` | 2 | 0 | 0 | — |
| `Map$$KeepLocationsForMultiSessionShop` | `0x190a0bc` | 159 | 26 | 24 | — |
| `Map$$DestroyLocationsKeptForMultiplayerShop` | `0x190a338` | 139 | 21 | 22 | — |
| `Map$$StartMulti` | `0x190a564` | 39 | 6 | 4 | — |
| `Map$$OnLoadingMultiplayerLevel` | `0x190a600` | 19 | 2 | 2 | — |
| `Map$$BackFromMulti` | `0x190a64c` | 57 | 8 | 8 | — |
| `Map$$UpdateAfterAddedExtraBaseReward` | `0x190a730` | 19 | 2 | 2 | — |
| `Map$$GetLocationName` | `0x190a77c` | 83 | 10 | 12 | — |
| `Map$$GetLocationPos` | `0x190a8c8` | 22 | 3 | 2 | `Map$$GetLocation` |
| `Map$$GetLocationPos` | `0x190a920` | 107 | 15 | 13 | `Map$$GetLocation` |
| `Map$$GetDistanceInMiles` | `0x190aacc` | 30 | 4 | 2 | `Map$$GetLocation` |
| `Map$$GetDistanceInMiles` | `0x190ab44` | 114 | 14 | 13 | — |
| `Map$$GetDistanceInMilesFlt` | `0x190ad0c` | 108 | 14 | 13 | — |
| `Map$$GetDistanceInMilesFlt` | `0x190aebc` | 91 | 11 | 10 | — |
| `Map$$GetFreeMissionLocationAround` | `0x190b028` | 135 | 16 | 25 | `Map$$GetDistanceInMiles` |
| `Map$$GetMissionLocationAround` | `0x190b244` | 121 | 13 | 23 | `Map$$GetDistanceInMiles` |
| `Map$$GetJobTown` | `0x190b428` | 222 | 26 | 38 | `Map$$GetDistanceInMiles`, `Map$$GetLocation` |
| `Map$$GetJobAttackTown` | `0x190b7a0` | 161 | 20 | 30 | `Map$$GetLocation` |
| `Map$$GetJobProtectTown` | `0x190ba24` | 146 | 17 | 28 | `Map$$GetLocation` |
| `Map$$GetFreeMissionLocationBetween` | `0x190bc6c` | 26 | 2 | 2 | — |
| `Map$$GetFreeMissionLocationBetween` | `0x190bcd4` | 352 | 38 | 55 | `Map$$GetLocation` |
| `Map$$UpdateDescription` | `0x190c254` | 25 | 3 | 3 | — |
| `Map$$PrintFreeTowns` | `0x190c2b8` | 150 | 16 | 20 | — |
| `Map$$RememberRandomTreasureIslandBeforeEnterIsland` | `0x190c510` | 25 | 3 | 2 | `Map$$SelectRandomTreasureIsland` |
| `Map$$SelectRandomTreasureIsland` | `0x190c574` | 20 | 2 | 2 | — |
| `Map$$SelectRandomTreasureIsland` | `0x190c5c4` | 349 | 49 | 50 | `Map$$GetDistanceInMilesFlt`, `Map$$GetLocation`, `OpenWorldGenerator$$GetPlayerMapOffset` |
| `Map$$SelectClosestTreasureIsland` | `0x190cb38` | 113 | 16 | 15 | `Map$$GetDistanceInMilesFlt`, `Map$$GetLocation` |
| `Map$$GetPlayerDistanceInMilesToTreasureIsland` | `0x190ccfc` | 201 | 29 | 26 | `Map$$FindTreasureIslandById`, `Map$$GetLocation`, `OpenWorldGenerator$$GetPlayerMapOffset` |
| `Map$$FindTreasureIslandById` | `0x190d020` | 43 | 4 | 8 | — |
| `Map$$IsValidTreasureIsland` | `0x190d0cc` | 67 | 11 | 7 | `Map$$FindTreasureIslandById`, `Map$$GetDistanceInMilesFlt`, `Map$$GetLocation` |
| `Map$$PrepareShipsList` | `0x190d1d8` | 348 | 39 | 72 | — |
| `Map$$OnClickSwitchShowShipsList` | `0x190d748` | 26 | 4 | 3 | — |
| `Map$$OnClickShipsListPrev` | `0x190d7b0` | 6 | 0 | 1 | — |
| `Map$$OnClickShipsListNext` | `0x190d7c8` | 16 | 2 | 2 | — |
| `Map$$OnClickShipsListSwitchShowPortShips` | `0x190d808` | 152 | 21 | 26 | `Map$$FillShipsList` |
| `Map$$OnClickShipsListPort` | `0x190da68` | 1 | 0 | 0 | — |
| `Map$$OnClickShipsListShip` | `0x190da6c` | 222 | 33 | 33 | `Map$$CenterOnLocation`, `Map$$GetLocation` |
| `Map$$ShowShipOnIndependentMissionDescription` | `0x190dde4` | 390 | 71 | 46 | `Map$$GetLocation`, `Map$$ShowDescriptionWindow` |
| `Map$$ReturnShipFromIndependentMission` | `0x190e3fc` | 23 | 2 | 2 | — |
| `Map$$SelectTownAsNewBase` | `0x190e458` | 47 | 7 | 5 | — |
| `Map$$OnPrepareScreenshot` | `0x190e514` | 1 | 0 | 0 | — |
| `MissionManagerNew$$Start` | `0x1915dfc` | 8 | 1 | 0 | `MissionManagerNew$$StartYielded` |
| `MissionManagerNew$$StartYielded` | `0x1915e1c` | 22 | 3 | 1 | — |
| `MissionManagerNew$$Rummors` | `0x1915e9c` | 63 | 2 | 19 | — |
| `MissionManagerNew$$AddMission` | `0x1915f98` | 95 | 14 | 14 | `MissionManagerNew$$Rummors` |

## Limits

Branch counts are syntactic, not path coverage. Large bodies are not automatically more important. Indirect calls, virtual dispatch, delegates and compiler-generated coroutine transitions are not captured as direct edges. This is a native control-flow audit, not reconstructed C# source.

## Reconstruction priority

Largest bodies in this set: `Map.FillMap`, `Map.FillShipsList`, `ShipAI.Update`, `OpenWorldGenerator.Update`, `OpenWorldGenerator.OtherShip`, `OpenWorldGenerator.GenerateTreasureIsland`, and `Map.InitLocations`. These are the next manual branch-reconstruction targets.