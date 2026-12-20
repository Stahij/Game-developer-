# Factions, ship registry and enemy-target selection (stage 19)

## Scope

This pass covers the first broad slice of the faction/ship encounter loop: the `eParty` domain, friend-relation storage, party classification APIs, the global ship registry, and the native implementation of nearest enemy-party ship selection. Evidence comes from the supplied IL2CPP `dump.cs` and ARM64 `libil2cpp.so`.

This is not a complete reconstruction of diplomacy or combat AI. Where a native helper's identity cannot be established from this binary evidence alone, it is described as an opaque predicate.

## 1. Faction identifier domain

The metadata enum `eParty` has values 0–50 (51 total):

- 0: player
- 1–13: named national/territorial parties (British, Spain, French, Denmark, Netherland, Portugal, USA, Haiti, Venezuela, Colombia, Mexico, Panama, Dominican)
- 14: whiteFlag
- 15: smugglers
- 16: freelancer
- 17–20: netPlayer1–netPlayer4
- 21: wic
- 22–28: pirate1–pirate7
- 29–43: p8–p22
- 44: lastPirate
- 45–50: netPlayer5–netPlayer10
- 51: num (sentinel/count, not a party identity)

This establishes a unified integer-coded party domain containing player, national, neutral/white-flag, smuggler, freelancer, multiplayer, special and pirate slots. The names p8–p22 are retained as-is; the metadata does not explain their semantic labels.

## 2. Party relation model

### Metadata-backed fields and APIs

`Party` stores:
- static `netPlayers` and `netAIparties` arrays;
- static `netPlayersNum`;
- static `player` boolean array;
- static `friend` eParty array;
- static radar-color array;
- a singleton instance and flag materials.

The exposed API includes `ResetFriends`, `SetFriend`, `OnResetPlayerHomeParty`, `GetFriend`, `GetRadarColor`, `SetPlayer`, `IsPlayer`, `IsNetPlayer`, `IsAvailable`, `GetRandomParty`, `GetRandomEnemyParty`, `IsPirateAlive`, `IsPirate`, `IsNation`, `GetRandomPirateParty` and `GetName`.

### Native-confirmed relation storage

- `Party.SetFriend(eParty,eParty)`: RVA `0x17D4B20`.
  - The function loads the static friend array.
  - It bounds-checks the first party index and writes the second party value at that index.
  - It then bounds-checks the second party index and writes the first party value at that index.
  - Therefore, the stored relation is symmetric: setting p1↔p2 updates both friend[p1]=p2 and friend[p2]=p1.
  - The method returns the static friend array reference after the writes.
- `Party.GetFriend(eParty)`: RVA `0x17D896C`.
  - It loads the same static array, checks the requested index against the array length, and returns the stored eParty value.
- `Party.GetRadarColor(eParty)`: RVA `0x17D8A08`.
  - Native code first reads the party's friend value via `GetFriend(0)` and compares it with the requested party.
  - A match returns the constant 5 in this path.
  - Otherwise it indexes a separate static color array using the party value and returns that entry.
  - The semantic name of radar-color value 5 is not recovered here.

The symmetric friend array is a compact one-to-one mapping, not a general arbitrary many-to-many diplomacy matrix. This conclusion follows from the single eParty value stored per party index and the symmetric two-write implementation. Whether other systems supplement this relation with additional hostility rules remains open.

### Classification limits

The metadata exposes `IsPirate`, `IsNation`, `IsPirateAlive` and random-party selectors. Their exact membership ranges and probability weights require separate method-level reconstruction; enum names alone are not sufficient to claim those rules.

## 3. Global ship registry

### Metadata-backed shape

`ShipsManager` (TypeDefIndex 3939) owns static:
- `Ship[] ships`;
- singleton `inst`;
- `List<BarrelTrap> barrels`;
- `List<CargoPickup> cargoPickups`;
- `shipsSetFireAfterCrewDied`.

Its 45-method surface covers:
- startup and yielded startup;
- ship spawning and registration/removal;
- all-ship and party-specific enumeration;
- ship counts by party and alive/cargo filters;
- nearest ship and nearest enemy-party ship;
- enemy checks/counts and white-flag/captured-ship queries;
- boarding/fighting target selection;
- fort target selection;
- multiplayer ship lookup;
- barrel and cargo-pickup registration, removal and lookup.

This is broader than an AI target helper: it is the shared registry/query service for world ships and several combat/interaction objects.

### Native-confirmed registration behavior

- `ShipsManager.Add(Ship)`: RVA `0x1843CA8`.
  - Reads the current static ship array and its length.
  - Iterates existing entries and uses an object/equality comparison against the incoming ship.
  - If an existing entry matches, the routine follows a replacement/update path rather than blindly appending a duplicate.
  - Otherwise it allocates a new array with capacity for one more entry, copies existing references, places the new ship, and stores the new array in the static field.
  - Exact equality semantics are delegated to a runtime/helper call; do not assume reference identity without resolving that helper.
- `ShipsManager.Remove(Ship)`: RVA `0x1843F64`.
  - Calls a helper on the supplied ship before scanning the current registry.
  - Iterates the registry and builds a new array excluding a matching entry.
  - Stores the rebuilt array back into the static field.
  - The exact helper's side effects are unresolved; the array rebuild/removal behavior is directly visible.
- `GetAllShips`, `GetAllShipsOfParty`, `GetAllNonNetPlayerShips` are distinct APIs, confirming that consumers can request different registry projections rather than always traversing the raw array.

## 4. Nearest enemy-party ship selection

### Method

`ShipsManager.FindNearestShipEnemyParty(Ship ship)` — RVA `0x184474C`.

The native body establishes the following control flow:

1. Null input exits with null.
2. Reads the input ship's party field at object offset `+0x34`.
3. Calls `Party.GetFriend` for that party and retains the returned party value.
4. Loads the global ship registry and iterates its entries.
5. For each candidate, performs runtime/object validity checks.
6. Reads the candidate party at offset `+0x34`.
7. Rejects candidate party values equal to:
   - whiteFlag (enum value 14);
   - the input ship's own party;
   - the input ship's mapped friend party.
8. Additional helper predicates are applied to the candidate and party relationship. One call receives both the candidate party and input ship party; its exact meaning is not proven from the current symbols.
9. For candidates surviving those tests, obtains position vectors for candidate and input ship, computes a 3D Euclidean distance (subtract components, square, sum, square-root), and compares against the current best distance.
10. The nearest qualifying candidate is retained and returned; if none qualifies, the result is null.

The initial best-distance value is loaded from the constant represented by `w29` in the function prologue (`0x186A0000` as assembled from MOVZ/MOVK, i.e. a large float threshold). The precise unit/meaning of that threshold is not named by metadata. The method is therefore a nearest-candidate search with a finite initial cutoff, not necessarily an unbounded nearest-neighbor query.

### What is and is not proven

Proven by native instructions:
- candidate iteration over the global ship array;
- exclusion of white-flag, own-party and mapped-friend-party candidates;
- candidate validity/predicate checks;
- 3D distance computation and nearest-distance comparison;
- null return when no candidate is selected.

Not yet proven:
- exact meaning of every opaque helper predicate;
- whether all candidate types are filtered by alive/cargo/mission state;
- whether the large initial distance is a world-unit constant or transformed threshold;
- how the chosen target is subsequently scored by ShipAI.

## 5. Integration with ShipAI

Previously established native evidence:
- `ShipAI.CheckTarget` (iterator MoveNext RVA `0x1808FC8`) calls `ShipsManager.FindNearestShipEnemyParty` on its ordinary path and applies a randomized wait interval.
- `ShipAI.SetBehaviour` at `0x18062C4` changes AI behavior/state fields and has special handling for at least the observed eAI values.
- `ShipAI.Update` at `0x1806D18` handles steering, duty state, return-to-start behavior and proximity/state branches.

Combined, these facts establish a concrete pipeline: ShipAI's target-check coroutine delegates candidate discovery to the shared ShipsManager registry, and candidate eligibility is partly party-based. This does not yet establish the complete behavior state machine or all combat target priorities.

## 6. Other party-related systems in scope

- `Pirates` contains static float fields `pirate`, `smuggler`, `sailor`, `merchant`, `nobleMerchant`, plus overview/text/location methods. These fields may represent distribution/weight parameters, but the metadata alone does not establish that interpretation. Native analysis of `GetPirateLocation` and `GetText` is still required.
- `TownsParty.UpdateParty(Location)` at RVA `0x18641D8` is a separate bridge between a location and party ownership/state. The method is not yet disassembled in this stage.
- `PartyShips` is a separate class in the metadata and should be examined alongside town-party and world-generation paths before claiming that `ShipsManager` alone owns faction fleets.

## 7. Next broad pass

Continue this same connected subsystem rather than switching to decorative generation:

1. Reconstruct the remaining `Party` classification and random-selection methods, including pirate alive/available rules.
2. Disassemble `ShipsManager.IsEnemyShip`, `CountEnemyShips`, white-flag/captured queries, party ship counts and target-to-board/fight methods.
3. Inspect `PartyShips` and `TownsParty.UpdateParty` to connect fleet composition and town ownership to the global party model.
4. Inspect `Pirates.GetPirateLocation` and related methods to determine how pirate/smuggler/merchant distribution is represented.
5. Trace the direct callers from `OpenWorldGenerator` and `ShipAI` into these systems and update the integrated dependency graph.

## Evidence files

- `/mnt/data/dumper_original/dump.cs`
- `/mnt/data/original_work/native/libil2cpp.so`
- Earlier stage 9, 10, 11, 12, 13 and 18 reports in this repository.
