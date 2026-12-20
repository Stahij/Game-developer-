# Faction and fleet rules: enemy filters, white-flag ships, town-party updates (stage 20)

## Scope and evidence

This stage expands the faction/ship pass across several related APIs instead of focusing on one isolated method. Evidence: IL2CPP metadata in `dump.cs` and ARM64 disassembly from the supplied `libil2cpp.so`. The analysis covers enemy predicates/counts, white-flag/captured ship queries, party ship counts, pirate-location mapping and town-party updates.

The native bodies contain runtime type checks and opaque helper calls. Those are reported as such rather than assigned guessed meanings.

## 1. Enemy ship predicates

### `ShipsManager.IsEnemyShip(eParty)` — RVA `0x1844FBC`

The method obtains the global ship array and traverses its entries. It performs runtime/object validity checks and evaluates candidate ships against the requested party. The body contains a secondary scan over a related ship/reference collection and calls an opaque helper with candidate/party arguments before accepting a match.

The important architectural point is that this is not a simple enum inequality test: it scans the current global ship registry and applies additional candidate checks. The precise semantics of the opaque helper and the secondary collection are unresolved.

### `ShipsManager.IsEnemyShip(eParty, Ship[] exceptShips)` — RVA `0x1845138`

This overload also iterates the global ship registry. For each candidate it:
- checks candidate validity;
- checks whether the candidate occurs in the supplied exclusion array;
- reads the candidate's party field at offset `+0x34`;
- rejects candidates whose party is the queried party or whiteFlag (14);
- invokes additional party/candidate helper predicates before returning true.

The exclusion array is therefore an explicit part of enemy-presence evaluation. This overload cannot be reduced to “does any ship have a different party?”

## 2. Enemy counts and white-flag/captured ship queries

Metadata exposes distinct entry points:

| Method | RVA | Role established by signature/name |
|---|---:|---|
| `CountEnemyShips(eParty, Ship[])` | `0x184532C` | Count enemy ships while excluding a supplied ship array |
| `CountEnemyShips(eParty)` | `0x1845524` | Count enemy ships for a party without explicit exclusions |
| `IsAliveEnemyWhiteFlagShip(eParty)` | `0x18456A4` | Boolean query for alive enemy white-flag ship |
| `CountAliveEnemyWhiteFlagOrCapturedShips(eParty)` | `0x184587C` | Count alive enemy ships in white-flag or captured state |
| `IsEnemyShipInArea()` | `0x1845A68` | Global area-level enemy-presence query |
| `RemovePartyShips(eParty)` | `0x1845BC8` | Remove all registry entries belonging to a party |
| `GetNumberOfPartyShips(eParty,bool,bool)` | `0x1845E28` | Count party ships with alive/cargo options |
| `GetNumberOfNonNetPlayerShips(bool,bool)` | `0x1845FA0` | Count non-network-player ships with alive/cargo options |

### White-flag/captured query structure

The disassembly of `IsAliveEnemyWhiteFlagShip` and `CountAliveEnemyWhiteFlagOrCapturedShips` shows iteration over the global ship array, runtime validity checks and explicit reads of ship party/state fields. The white-flag path checks party value 14 and compares a separate ship party/state value against the queried party. It then reads a ship component/reference and a field at component offset `+0x98`, passing that value to another helper. The helper's semantic meaning is not identified from the available symbols.

Consequently, the metadata names accurately identify the high-level query category, but “alive” and “captured” should not be equated with a particular low-level flag until the component layout and helper are resolved.

## 3. Party ship counts and lifecycle

- `GetNumberOfPartyShips` explicitly accepts `onlyAlive` and `includeCargo`. The API therefore distinguishes a total party fleet count from a filtered count and allows cargo ships to be included/excluded.
- `GetNumberOfNonNetPlayerShips` applies the same two policy parameters to the non-network-player population.
- `RemovePartyShips` is a separate bulk operation, distinct from removing one ship through `Remove(Ship)`.
- `OnShipSetFireAfterCrewDied` and `GetCountOfShipSetFireAfterCrewDied` expose a separate counter for ships entering the “set fire after crew died” path. This is another lifecycle category tracked by the manager.

The exact boolean branch meanings and ship-state tests should be confirmed from the complete native method bodies before implementing a replica.

## 4. Town-party update bridge

### Metadata

`TownsParty` contains a static `object[] TownsToChange` and exposes `UpdateParty(Location)` at RVA `0x18641D8`.

### Native control-flow observations

The method:
- initializes and reads several static object/array references;
- iterates a collection using an integer index;
- accesses candidate objects and performs runtime type checks against a shared type descriptor;
- reads an integer field from the supplied `Location` at offset `+0x3C`;
- compares that value with an integer obtained from a helper on the candidate object;
- performs additional collection lookups for further entries.

The method is clearly a location-driven update routine over a small set of configured town-related objects. However, the exact mapping of array slots to town roles and the write target/value are not established by this excerpt alone. The static name `TownsToChange` suggests scheduled or configured party changes, but the semantics must be confirmed by following the method through its full tail and resolving the candidate type.

## 5. Pirate location mapping

### Metadata

`Pirates.GetPirateLocation(int)` is at RVA `0x17DA1B0`. It takes an integer index and returns an integer location identifier. The class also exposes static float fields `pirate`, `smuggler`, `sailor`, `merchant` and `nobleMerchant`.

### Native observations

The method branches on the supplied index and contains several explicit cases. Some cases inspect a global game-state field at offset `+0x58` and choose among different integer return values; another path calls a location-related helper using the supplied index. This proves that the result is conditional on both the requested index and current global state, rather than a simple fixed array lookup.

The meaning of each index and the global state field are not established by the current evidence. The five static float fields remain unlabelled probability/weight candidates, not confirmed spawn weights.

## 6. What this adds to the integrated model

The current evidence now supports a richer model:

- `Party` provides a compact symmetric friend mapping.
- `ShipsManager` owns the global ship registry and exposes several distinct views of it: enemy presence, enemy counts, white-flag/captured counts, party totals, non-network-player totals, boarding/fighting targets and bulk removal.
- Enemy detection includes exclusion lists and opaque helper predicates, so it is more nuanced than comparing two faction IDs.
- Town-party changes are driven through a location-based update method and a configured static collection.
- Pirate-location selection is conditional on global game state and is not simply a constant mapping.

## 7. Remaining work in this connected direction

1. Resolve the opaque helpers called by enemy and white-flag/captured queries by identifying their metadata methods and disassembling their bodies.
2. Finish the full `TownsParty.UpdateParty` body and identify the candidate object type and the exact mutation performed.
3. Reconstruct `Party.IsAvailable`, `GetRandomParty`, `GetRandomEnemyParty`, `IsPirateAlive`, `IsPirate` and `IsNation` as a coherent faction-selection policy.
4. Reconstruct `FindShipToBoard`, `FindShipToFight` and `FindShipToAIFight` together, comparing their candidate filters.
5. Trace `PlayerMulti.partyShips` and `PartyShips.arr` to determine how multiplayer/AI party fleets relate to the global registry.

## Limitations

- Method names and signatures come from metadata; they do not reveal all semantics.
- Calls to unresolved helpers are intentionally not assigned guessed meanings.
- This is native control-flow reconstruction for selected methods, not recovered original C# source.
