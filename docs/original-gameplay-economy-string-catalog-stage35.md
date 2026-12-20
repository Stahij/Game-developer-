# Stage 35 — original metadata gameplay identifier extraction

## Input provenance

This report is based on the original 10.3.1 XAPK supplied for this project. The UTF-8 metadata-string export in the original-analysis archive contains 103,207 entries. Its SHA-256 is `0931050f8f7c0495fc5eae9e829cdc5596ffa42d9e12f3a35eff32cb1de2fe15`.

The extraction is deliberately performed on the metadata string table, not on a guessed C# source tree. Strings are evidence of identifiers and embedded source-path labels, but a string hit alone does not prove a method's owner, call order, or runtime behavior.

## Results

The keyword catalog matched 5,339 string entries and 5,024 unique values:

| Heuristic category | Matching entries | Unique values |
|---|---:|---:|
| Economy and trade | 1,185 | 1,182 |
| Ship management | 1,366 | 1,355 |
| Missions and quests | 1,349 | 1,211 |
| Persistence | 1,793 | 1,630 |

Categories intentionally overlap. The keyword classifier also includes framework/vendor noise, especially for broad terms such as `load`, `save`, `reward` and `store`. These counts are inventory metrics, not counts of game methods.

## Directly observed game identifiers

### Economy, cargo and trade

The metadata string table contains identifiers including:

- Cargo model and helpers: `Cargo`, `CargoHelper`, `CargoHold`, `CargoPickup`, `InitCargo`, `GetCargoCount`, `GetCargoSize`, `GetTotalSellCargoValue`.
- Price paths: `BuyPrice`, `SellPrice`, `SellPriceSmuggler`, `SellPriceJob`, `GetFlatSellPrice`, `GetSellPrice`, `GetBuyPrice`.
- Transactions/UI: `BuyCargo`, `SellCargo`, `OnSellCargoInShop`, `ProceedBuy`, `ProceedSell`, `Ship_UI_CargoExchange`.
- Cargo sourcing: `GetRandomCivilCargo`, `GetSmugglerCargo`, `GetEventExpensiveCargo`, `GetFloatingExpensiveCargo`, `GetCheapCargo`, `GetExpensiveCargo`.
- Merchant/location state: `AddInfoMerchantsAutoCargo`, `infoMerchantsAutoCargo`, `IsCargoProducedInBuilding`.

This establishes a richer cargo/trade surface than a single generic inventory: there are separate price identifiers for ordinary, smuggler and job sales, plus cargo generation and merchant information identifiers. Exact formulas and call dependencies still require native method-body analysis.

### Ship ownership, maintenance and crew

Observed identifiers include `CrewManager`, `UpdateCrew`, `GetCrewPayment`, `HireCrewMul`, `GetCrewCount`, `HasSailCrew`, `HealAllCannons`, `HasDamagedCannons`, `GetExistingCannons`, `GetCannonsCount`, `hullRepairPrice`, `sailRepairPrice`, `cannonMountPrice`, `Ship_UI_Repairs`, `Ship_UI_Upgrades`, `GetUpgradePriceMul`, `AddRandomUpgrades` and `HasUpgrade`.

### Missions and objectives

The string table contains `Mission_Cargo`, `Mission_HelpMerchant`, `Mission_Smuggler`, `Mission_SideQuest`, `Mission_AttackTown`, `Mission_CaptureShip`, `Mission_Intercept`, `Mission_ProtectTown`, `MissionManagerNew`, `SideQuestsManager`, `transportCargoToTown` and `CheckFinished_TransportCargoToTown`.

### Persistence

Observed names include `CloudSave_Game`, `GetSaveString`, `GetSaveStringShip`, `GetSaveStringBuilding`, `SaveCustomChanges`, `saveName` and `GetMoney`. These names do not reveal the complete save schema or prove which fields are persisted.

## Source-path evidence

The metadata includes source-path strings for game classes, including:

- `Assets/Scripts/Cargo.cs`, `CargoHelper.cs`, `CargoHold.cs`, `CargoPickup.cs`
- `Assets/Scripts/CrewManager.cs`
- `Assets/Scripts/Ship_UI_CargoExchange.cs`, `Ship_UI_Repairs.cs`, `Ship_UI_Upgrades.cs`
- `Assets/Scripts/Mission_Cargo.cs`, `Mission_HelpMerchant.cs`, `Mission_Smuggler.cs`
- `Assets/Scripts/MainMenu/CloudSave_Game.cs`

The original source files themselves are not embedded by these path strings; the paths are labels retained in metadata.

## Reconstruction priorities

1. Recover native bodies for `Cargo`, `CargoHelper`, `CargoHold` and `Ship_UI_CargoExchange`; derive cargo capacity, transfer, and transaction rules.
2. Trace `GetBuyPrice`, `GetSellPrice`, `SellPriceSmuggler`, `SellPriceJob` and `GetTotalSellCargoValue` to establish exact pricing and rounding.
3. Trace crew payment and ship repair/upgrade cost calculations, then connect those to player currency mutations.
4. Recover save/load serialization around `CloudSave_Game`, player state, ship state and cargo state.
5. Link mission objective identifiers to event producers and completion predicates.

## Limits

The catalog is a string-table extraction. It does not infer signatures, native addresses, field offsets, control flow or formulas. Those require the original IL2CPP method metadata and ARM64 disassembly. No formula is invented in this report.
