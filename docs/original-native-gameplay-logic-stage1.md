# Original gameplay logic recovery — native ARM64, stage 1

Target is exclusively the original **The Pirate: Caribbean Hunt 10.3.1** ARM64 library. No modified APK was used in this stage.

## Inputs and method-address recovery

- Original XAPK: `com.homenetgames.pirates_1031.xapk`.
- ARM64 library extracted from its `config.arm64_v8a` split: `lib/arm64-v8a/libil2cpp.so`.
- Metadata extracted from the base APK: `global-metadata.dat`, version 39.
- Il2CppDumper-Pro v6.7.48 completed against those original inputs and generated 144,000 `ScriptMethod` records.
- The metadata and method map provide method names/signatures/RVAs; actual behavior below is reconstructed from ARM64 instructions, not from AssetRipper's placeholder C# bodies.

The repository now contains `tools/il2cpp_disassemble_methods.py`, which takes the original ELF and Il2CppDumper `script.json` and exports ARM64 disassembly for selected gameplay classes. Example:

```bash
python tools/il2cpp_disassemble_methods.py original/libil2cpp.so original/script.json \
  --classes Player Ship ShipControl ShipAI ShipsManager \
  --output original-gameplay-arm64.asm
```

## 1. Player — economy, encoded values and experience

### Gold

Recovered methods:

- `Player.GetGold` — RVA `0x17C1514`
- `Player.SetGold` — RVA `0x17B7BF8`
- `Player.AddGold` — RVA `0x17B69F0`
- `EncodedInt.getValue` — RVA `0x171C8E4`
- `EncodedInt.setValue` — RVA `0x171C9A0`

`Player.gold` is an `EncodedInt` static field at offset `0x34` in the Player static-data block. `GetGold` passes that 20-byte value to `EncodedInt.getValue`.

The recovered `EncodedInt` layout is:

| Offset | Field |
|---:|---|
| 0x00 | xorHash |
| 0x04 | encValue |
| 0x08 | fakeValue |
| 0x0C | plainValue |
| 0x10 | inited |

On first access, the value initializes a random hash using `UnityEngine.Random.Range(10000, 1000000000)`. It then stores:
- `encValue = xorHash XOR plainValue`
- `fakeValue = encValue XOR 12345`
- `plainValue = value`
- `inited = true`

The getter returns `xorHash XOR encValue`, which reconstructs the plain value. The setter refreshes the derived fields and updates the plain value. This is an obfuscation/anti-tamper representation, not cryptographic protection: the plain value is also present in the structure.

`Player.AddGold(delta)` performs the following operations:

1. Reads current gold through `GetGold`.
2. Adds the signed delta using a widened integer.
3. Clamps the result to the inclusive range **0…2,146,483,647**.
4. Converts the result to `EncodedInt` and writes it back to `Player.gold`.

`Player.SetGold(value)` writes the supplied value through the `EncodedInt` conversion path; unlike `AddGold`, the inspected setter body does not perform the same explicit lower/upper clamp.

### Experience and level progression

Recovered method: `Player.AddExperience`, RVA `0x17C16AC`.

The function adds the requested experience to the encoded experience field at static-data offset `0x88`. Before adding, it checks `Player.upgrade` and calls the upgrade's `Have(15)` test. If that flag is active, the incoming amount is multiplied by **1.2** (the referenced float constant is 1.2).

After updating experience, it repeatedly checks the level threshold:

```text
threshold(level) = 40 * (level + 1)^2
```

If current experience exceeds the threshold, the function increments the level and awards one skill point. When the prior level equals 1, the code takes an additional one-skill-point branch. The loop rechecks the threshold after a level increase, so a sufficiently large experience grant can advance multiple levels in one call.

This is the recovered native control flow; exact UI notifications and persistence side effects are handled by other methods and are not inferred here.

## 2. Ship — state, speed and damage model

### Recovered fields relevant to runtime behavior

From the original `Ship` type layout:

| Offset | Field | Meaning supported by name/type |
|---:|---|---|
| 0x28 | manifest | Ship's persistent cargo/crew/hull record |
| 0x34 | party | Faction/party identifier |
| 0x118 | stern | Steering input/state |
| 0x11C | sizeV | Ship size vector |
| 0x138 | mode | Ship mode |
| 0x194 | sailState | Sail configuration |
| 0x1A0 | currentSpeed | Current movement speed |
| 0x1E0 | aiShip | Ship AI component |
| 0x28 static | immune | EncodedInt immunity state |

### Speed and sails

- `Ship.GetSpeed` at `0x17EE878` is a direct read of `currentSpeed` at `this + 0x1A0`.
- `Ship.GetNominalSpeed` is a separate vector calculation; it must not be conflated with the instantaneous current-speed field.
- `Ship.SetSailState` is a direct state setter.
- `FullSail`, `FrontSail`, `BackSail` and `Stop` are thin wrappers that pass the corresponding sail-state value into `SetSailState`.
- `Ship.GetHP(type)` dispatches to the ship's `Manifest`: type 0 reads `Manifest.GetHull()`, type 1 reads `Manifest.GetSail()`, and type 2 reads `Manifest.GetCrew()`. Missing manifest returns zero.

### Immunity

`Ship.SetImmune(bool)` stores a normalized boolean through the `EncodedInt` setter into the static `Ship.immune` field (static offset `0x28`). `Ship.IsImmuneOn()` reads the same encoded field. This is a global/static immunity switch, not an instance field on an individual ship.

### Damage entry points

The native method map and code identify separate damage paths:
- `Ship.Hit` — top-level damage dispatcher;
- `Ship.HitSail` — sail damage;
- `Ship.HitCrew` — crew damage, with a `reduceByHull` argument;
- `Ship.HitHull` — hull damage, with an explicit collision-origin flag.

The `Hit` body dispatches into specialized damage routines. Full numeric damage formulas and all mitigation branches remain to be transcribed in the next pass; no generic formula is assumed here.

## 3. ShipAI — behavior state and target acquisition

### State layout

The original `ShipAI` object has:
- `target` at `0x20`;
- `ship` at `0x28`;
- `type` at `0x30`;
- `ready` at `0x34`;
- `followAndAvoid` at `0x44);
- `targetAvoid` at `0x48`;
- `avoidFort` at `0x50`;
- `startPoint` at `0x68`;
- `attackDistance` at `0x70`;
- `backToStartPoint` at `0x74`;
- `abordageFight` at `0x75`.

### SetBehaviour

`ShipAI.SetBehaviour(type)`, RVA `0x18062C4`, writes the requested AI type into the component's `type` field. It has special branches for type values 3 and 6:
- type 3 updates the attached ship's mode field to value 2 when required, then stores AI type 1;
- type 6 starts the escape-check coroutine, passes its result through the movement/behavior helper, and normalizes the stored type to 0.

The remaining path checks the attached ship and transform references before applying follow-up behavior. The exact enum names should be confirmed against the enum declaration before assigning user-facing labels to the numeric values.

### Periodic target acquisition

The generated coroutine `ShipAI.<CheckTarget>d__28.MoveNext`, RVA `0x1808FC8`, is real native code (unlike the AssetRipper placeholder). It:
1. Uses coroutine state values to resume or finish its wait cycle.
2. Checks whether the owning AI is on duty.
3. Uses a special target source for AI type 5; otherwise it calls `ShipsManager.FindNearestShipEnemyParty`.
4. Stores the selected target in the iterator/AI state.
5. Updates sail behavior when the selected target changes or becomes invalid.
6. Schedules the next scan using a randomized wait in the **2–5 second** range in the initial scan path.

This establishes that target acquisition is periodic rather than performed on every frame.

### Fire and combat hooks

`ShipAI.CastFire(direction)` computes directional firing geometry from transforms, ship dimensions and the requested battery direction, then performs the relevant spatial/line checks before returning whether the shot can be cast. `ShipAI.Fire(direction)` is a separate execution path. Detailed cannon selection, ammo consumption and hit resolution remain to be documented from the called methods.

## 4. ShipsManager — ship registry and target selection

The static `ShipsManager.ships` array is the central scene-level ship registry. Native code confirms:
- `Add(ship)` and `Remove(ship)` mutate the registry;
- `GetAllShipsOfParty(party)` filters by party;
- `FindNearestShipEnemyParty(ship)` iterates registered ships and filters invalid/null entries, the source ship, and non-enemy party values before comparing candidates;
- `FindShipToFight(ship)` and `FindShipToAIFight(ship)` are distinct target-selection routines.

`FindShipToAIFight` checks the source ship's validity, iterates the registered ship array, excludes null candidates and candidates in the excluded party value 14, excludes matching party IDs, checks candidate liveness, then uses world positions, forward vectors and ship-size fields in its geometric selection. It is not simply a nearest-distance lookup: directional geometry is part of the decision.

The exact numeric enum meaning of party 14 and every geometric threshold must be resolved against the enum and constants before naming them in gameplay terms.

## 5. ShipControl — player input bridge

The `ShipControl` object stores the currently controlled ship at `this + 0x20`.

- `ShipControl.Fire(direction)` runs the associated firing effect path and, if a controlled ship exists, forwards the direction to `Ship.Fire(direction)`.
- `FireAuto()` is a separate auto-fire entry point and delegates into the control/fire path after checking its own conditions.
- `SetSail(value)` and `SetSailBack(value)` inspect the controlled ship's current `sailState`, call the relevant `Ship` sail-state wrapper, update ship mode, and emit multiplayer event codes 251, 252 or 253 on transition branches.
- `SetBattery` is a thin forwarder into the overload that accepts the active-selection flag.

Thus ShipControl is an input/UI and synchronization layer; actual sail state and firing behavior are applied to the Ship object.

## Confidence and remaining work

**Directly recovered from ARM64 instructions:** the EncodedInt representation; gold clamp in AddGold; experience multiplier and level threshold; Ship speed/HP field access; global immunity storage; AI state writes; coroutine target-scan call graph; ship registry filtering and geometric target-selection structure; ShipControl forwarding and sail-state transition structure.

**Still open:** complete Ship.Hit/HitCrew/HitHull numeric formulas; complete ShipAI.CastFire/Fire behavior; exact eAI/eParty/eSailState enum names; full ShipsManager candidate geometry thresholds; complete ShipControl steering and battery selection rules.

The next native pass should continue within the original binary only, prioritizing damage resolution (`Ship.Hit`, `HitCrew`, `HitHull`), cannon firing/ammunition and the remaining AI coroutine state machines. No modified-build comparison is needed to perform that work.
