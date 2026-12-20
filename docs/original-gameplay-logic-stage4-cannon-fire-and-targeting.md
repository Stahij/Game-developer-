# Original gameplay logic recovery — stage 4
## CannonBattery execution, ship firing geometry, AI line-of-fire and mortar

Target: original *The Pirate: Caribbean Hunt* 10.3.1 ARM64 IL2CPP binary.
All addresses below are RVAs in the original `libil2cpp.so`. Names/signatures are resolved against the Il2CppDumper-Pro method catalog, not guessed from offsets.

## 1. Resolved CannonBattery call graph

The call targets inside `Ship.Fire` resolve to:

| RVA | Original method | Signature |
|---|---|---|
| `0x1789C8C` | `CannonBattery.Ready` | `bool Ready()` |
| `0x1789FC8` | `CannonBattery.IsDouble` | `bool IsDouble()` |
| `0x178A1F8` | `CannonBattery.Fire` | `List<int> Fire()` |
| `0x17F7CF8` | `Ship.CastFire` | `Ship CastFire(int d, float offset)` |
| `0x17F7C70` | `Ship.GetFireDir` | `Vector3 GetFireDir(int d)` |
| `0x194A604` | `MultiplayerGame.OnShipShoot` | `void OnShipShoot(Ship ship, Vector3 dir, bool mortar)` |

This resolves the earlier uncertainty around battery readiness and execution: the selected battery has explicit readiness, double-gun state, and a firing method returning a list of integer results.

## 2. `Ship.Fire(int direction)`

- RVA: `0x17F8354`
- Full native span: `0x17F8354–0x17F8924` (373 disassembled instructions).

Confirmed control flow:
1. Validate the ship battery array at offset `0x140`, check the direction against array length, and fetch that battery.
2. Check Unity object validity and call `CannonBattery.Ready()`. If not ready, exit.
3. Fetch the battery again and call `CannonBattery.IsDouble()`; if the check fails, exit.
4. Store selected direction at Ship offset `0x54` and set byte flag at `0x50`.
5. Read the battery ammo type at battery offset `0x30`, cache it at Ship offset `0x60`, and call a battery ammo/state helper at `0x1789FC8`.
6. Call `CannonBattery.Fire()`, which returns a `List<int>`. This returned list is consumed by the remaining firing path.
7. Compute one or more firing origins/target directions through `Ship.CastFire(direction, offset)`. The native code calls it with offsets 0, +1 and -1 in separate geometric branches.
8. Compute a normalized vector between world positions and evaluate an angular relationship using a dot product, square root, clamp to [-1,1], and `acos`. The resulting angle is stored at Ship offset `0x9C`.
9. Convert/log the angle through `DevConsole.Log`, obtain the final direction through `Ship.GetFireDir(direction)`, and notify `MultiplayerGame.OnShipShoot(ship, dir, false)`.
10. A success path invokes `SoundManager.Play(105)`; other paths return without firing.

The function contains substantial transform/geometry logic. The precise mapping of offsets 0/+1/-1 to physical cannon barrels is not assigned until the related ship layout/enum data is cross-referenced. The disassembly establishes that firing is not simply a single projectile spawn call: the battery produces a list of fired cannon indices/results, and the ship computes the shot direction/angle and multiplayer notification.

## 3. `CannonBattery.Fire()` and battery state

The method catalog establishes the following public/native methods in this class:
- `Ready()` at `0x1789C8C`
- `GetExistingCannons()` at `0x1789D10`
- `IsDouble()` at `0x1789FC8`
- `SetAmmo(int)` at `0x1789FE8`
- `NextAmmo()` at `0x178A0B4`
- `Fire()` at `0x178A1F8`
- `Hit(int)` at `0x178AC88`
- `GetRange()` at `0x178B03C`

These symbols expose the battery's state machine surface: readiness, remaining/existing cannon count, double mode, ammunition, firing, damage to an individual cannon and effective range. This stage resolves the call graph; it does not yet claim the complete internal body of `CannonBattery.Fire` has been reconstructed.

## 4. `Ship.CastFire(int d, float offset)`

- RVA: `0x17F7CF8`

The method obtains the ship transform position and direction basis vectors (right and forward). It obtains the selected battery's range through `CannonBattery.GetRange()` and uses `Physics.SphereCast` to test the path. On a hit it obtains the collider, checks its parent transform and resolves a component on that object. It therefore implements a physics-based obstruction/target test for a battery firing direction, not just a direction-vector calculation.

The returned Ship reference is used by `Ship.Fire` to determine the relevant target/geometry. Exact component type and all hit acceptance branches require the generic GetComponent metadata and the remainder of the method body to be mapped; no target class is inferred here.

## 5. `Ship.FireAndChange(int direction)`

- RVA: `0x17F8928`

This method repeats the battery validation/readiness path, checks `CannonBattery.IsDouble()`, stores direction and ammo-related state, and invokes `CannonBattery.Fire()`. It also calls `UnityEngine.Random.Range(0,100)` and compares the result with decimal 49 (the branch uses a threshold around 49/50 depending on comparison direction), then may call `CannonBattery.NextAmmo()`. The routine subsequently performs the same ship cast/geometry and direction-notification path. This is a fire-and-ammunition-cycle path distinct from the basic `Ship.Fire` entry point. The exact random threshold semantics should be read from the branch instruction before translating it into a probability statement.

## 6. `Ship.FireMortar()`

- RVA: `0x17E920C`
- Signature: `bool Ship.FireMortar()`

Resolved call targets:
- `CargoHold.GetCount(int type)` at `0x1870684`
- `Mortar.Fire()` at `0x192F684`
- `CargoHold.Add(int type, int i)` at `0x1870948`
- `MultiplayerGame.OnShipShoot(ship, dir, true)` at `0x194A604`
- `SoundManager.Play(int type)` at `0x18597D0`

The method checks that the ship and mortar references are valid, checks cargo count for the mortar ammunition type, calls `Mortar.Fire()`, updates the cargo count through `CargoHold.Add`, computes a world firing direction using the ship transform rotation and an Euler-derived quaternion, notifies multiplayer with the mortar flag set to true, and plays a sound. It returns a boolean indicating whether the mortar firing path succeeded.

## 7. AI and player line-of-fire checks

### `ShipAI.CastFire(int d)` — RVA `0x1806510`

Uses the controlled AI ship's transform, obtains the selected battery with `Ship.GetBattery(direction)`, reads its range through `CannonBattery.GetRange()`, and performs a `Physics.SphereCast`. It inspects the hit collider and parent/component relationships to determine whether the line of fire is blocked or intersects a relevant object. It returns a boolean.

### `ShipControl.CastFire(int d)` — RVA `0x1812620`

Uses the player-controlled ship at control offset `0x20`, transform position/right/forward vectors, battery range, and `Physics.SphereCast`. It inspects the hit collider and parent object/component, then uses `MultiplayerGame.ArePartiesEnemies(party1, party2)` and `Party.GetFriend(p)` to decide whether a detected ship is a valid enemy target. This confirms that player firing obstruction/target checks include party relationship logic, not only geometric collision.

## 8. Ammunition UI/control path

### `ShipControl.SetAmmo(int ammo)` — RVA `0x180B09C`

When the requested ammo value is nonzero, the control method checks the selected battery and forwards the operation to the controlled ship using `Ship.SetDouble(direction, false)` and `Ship.SetAmmo(direction, ammo)`, then refreshes the battery UI. When the request is zero, it follows a separate inventory/resource path, obtains an ammo/resource object and dispatches an event with code `0x133` (307). The event's semantic name is not inferred from the integer alone.

## 9. Confirmed method map for next analysis

| Class | Method | RVA |
|---|---|---:|
| CannonBattery | Ready | `0x1789C8C` |
| CannonBattery | GetExistingCannons | `0x1789D10` |
| CannonBattery | IsDouble | `0x1789FC8` |
| CannonBattery | SetAmmo | `0x1789FE8` |
| CannonBattery | NextAmmo | `0x178A0B4` |
| CannonBattery | Fire | `0x178A1F8` |
| CannonBattery | Hit | `0x178AC88` |
| CannonBattery | GetRange | `0x178B03C` |
| Mortar | Fire | `0x192F684` |
| Ship | Fire | `0x17F8354` |
| Ship | FireAndChange | `0x17F8928` |
| Ship | FireMortar | `0x17E920C` |
| Ship | CastFire | `0x17F7CF8` |
| ShipAI | CastFire | `0x1806510` |
| ShipControl | CastFire | `0x1812620` |
| ShipControl | SetAmmo | `0x180B09C` |

## Remaining work

- Disassemble and reconstruct every `CannonBattery` method, especially `Fire`, `Ready`, `NextAmmo`, `Hit`, and `GetRange`.
- Resolve the generic component type in the sphere-cast hit path and map collider ownership.
- Trace projectile/mortar creation, ballistic trajectory, collision and impact damage.
- Resolve the numeric ammo and direction enums from metadata and call sites.
- Trace the multiplayer event and sound/effect paths without conflating local simulation with network replication.

This stage documents the resolved firing call graph and verified native behavior. It is not a claim that the entire naval combat subsystem is finished.
