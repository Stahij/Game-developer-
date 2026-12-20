# Original gameplay logic recovery — stage 5
## CannonBattery state machine and cannon-level firing

Target: original *The Pirate: Caribbean Hunt* 10.3.1 ARM64 IL2CPP binary.
Evidence: disassembly of original `libil2cpp.so`, cross-referenced with original Il2CppDumper metadata and `dump.cs`. RVAs below are original native addresses.

## 1. CannonBattery object layout

The original metadata defines these fields:

| Offset | Field | Type |
|---|---|---|
| `0x20` | `dir` | `batteryDirection` |
| `0x28` | `ship` | `Ship` |
| `0x30` | `ammoType` | `eCargo` |
| `0x38` | `cannon` | `Cannon[]` |
| `0x40` | `size` | `float` |
| `0x44` | `center` | `float` |
| `0x48` | `doubleAmmo` | `bool` |
| `0x50` | `maxDelay` | `ObscuredFloat` |
| `0x68` | `delay` | `float` |
| `0x6C` | `hidden` | `bool` |
| `0x70` | `cannonsCount` | `int` |
| `0x74` | `noAmmo` | `bool` |
| `0x78` | `time` | `float` |
| `0x7C` | `batteryMode` | `eShipMode` |
| `0x80` | `angle` | `float[][]` |

The direction enum is explicitly defined in metadata:
- `right = 0`
- `left = 1`
- `front = 2`
- `back = 3`

## 2. Readiness and reload progress

### `Ready()` — RVA `0x1789C8C`

Native implementation reads `delay` at `this + 0x68`, compares it with zero and returns the ARM condition `LS`. For ordinary finite values this is true when `delay <= 0`; the ARM condition also treats unordered/NaN as LS, so the exact machine predicate is `delay <= 0 OR unordered`.

### `LoadPercent()` — RVA `0x1789C9C`

Reads the current delay and obtains the maximum delay through the `ObscuredFloat` getter on the field at `0x50`. Returns:
`1.0 - delay / maxDelay`.

No extra clamp is visible in this method. If callers require [0,1] clamping, that must happen elsewhere.

## 3. Existing cannon count

### `GetExistingCannons()` — RVA `0x1789D10`

Iterates the `cannon[]` array at `0x38`. For each non-null, valid Unity object it reads the cannon's `enabled` byte at offset `0x90` and adds that byte to an integer accumulator. It returns the sum. This is not simply the array length: disabled/destroyed/missing cannon objects are not counted as existing.

### `GetCannonsCount()` — RVA `0x1789DE4`

Returns the configured `cannonsCount` field at offset `0x70`.

### `HasDamagedCannons()` — RVA `0x1789BB8`

Iterates the cannon array and checks valid cannon components; it returns true when it finds a cannon whose state indicates damage. The method is used by repair/maintenance paths; its exact per-cannon condition is in the extracted method assembly.

## 4. Double-shot state

### `IsDouble()` — RVA `0x1789FC8`

Returns true only when `doubleAmmo` at `0x48` is true and `ammoType` at `0x30` equals zero.

### `SetDouble(bool val)` — RVA `0x1789DEC`

Normalizes the input to a byte and compares it with the current state. If the value changes and current ammo type is zero, it unloads/reloads the battery state, writes `doubleAmmo`, and calls `Manifest.SetBatteryAmmo(dir, ammoType, doubleAmmo)` through the owning ship's manifest. The battery then refreshes its load state. If ammo type is not zero, the double setting does not take the same reload/update branch.

## 5. Ammo state and cycling

### `GetAmmo()` / `NoAmmo()`

- `GetAmmo()`, RVA `0x178A0AC`: returns `ammoType` at offset `0x30`.
- `NoAmmo()`, RVA `0x178A0A4`: returns `noAmmo` at offset `0x74`.

### `SetAmmo(eCargo a)` — RVA `0x1789FE8`

If requested ammo equals the current type, it returns immediately. Otherwise it unloads the battery, writes the new ammo type, and calls `Manifest.SetBatteryAmmo(dir, ammoType, doubleAmmo)` on the owning ship. It then loads the battery again. This confirms that changing ammunition updates both the component's local state and the ship manifest.

### `NextAmmo()` — RVA `0x178A0B4`

The routine first unloads the battery. It advances the ammo type through a four-value cycle using modulo-4 arithmetic. For each candidate it calls `Ship.GetCargoCount(candidate)`; if that candidate has no more than one unit available, it advances again. The search checks subsequent candidates and eventually wraps to the original value if no candidate passes. It then updates `ammoType`, calls `Manifest.SetBatteryAmmo(dir, ammoType, doubleAmmo)`, and reloads the battery.

Important: the native comparison is `GetCargoCount(candidate) > 1`, not merely greater than zero. The selected type must have more than one unit in the ship cargo according to this method's check.

## 6. Ammo-dependent range

### `GetRange()` — RVA `0x178B03C`

The method returns fixed float constants based on `ammoType` and, for ammo type zero, `doubleAmmo`:

| Ammo numeric value | Condition | Returned range |
|---:|---|---:|
| 0 | `doubleAmmo == true` | 50 |
| 0 | `doubleAmmo == false` | 140 |
| 1 | any | 130 |
| 2 | any | 40 |
| 3 | any | 60 |
| other | any | 100 |

The ammo enum names are not assigned here because the enum definition must be cross-checked separately. These are exact float constants decoded from the ARM64 immediate values.

## 7. Battery firing dispatch

### `Fire()` — RVA `0x178A1F8`

The routine creates a `List<int>` result and iterates the `cannon[]` array. For each valid Unity cannon object it checks:
1. The cannon reference exists and passes Unity object validity.
2. The cannon is enabled (`Cannon.enabled`, byte at offset `0x90`).
3. `Cannon.HasAmmo()` returns true.

For each eligible cannon it invokes:
`Cannon.Fire(angle, ammoDouble, party, shootOffset)`.

Arguments are assembled from:
- per-cannon angle data in the battery's `angle[][]` field at `0x80`;
- the battery's double-ammo state at `0x48`;
- owning ship's party field at Ship offset `0x34`;
- per-cannon index/offset information.

The returned coroutine/object from `Cannon.Fire` is started through Unity coroutine machinery. The cannon index is appended to the returned `List<int>`. If at least one cannon was fired, the battery starts `CreateFireSmokes()`. Finally the battery updates its load/reload state and returns the list of fired cannon indices.

This establishes the division of responsibility:
- `CannonBattery.Fire` selects eligible cannon components, starts their fire routines and reports which indices fired.
- `Cannon.Fire` owns the cannon-level projectile/effect sequence.
- `Ship.Fire` consumes the returned index list and performs ship-level direction, target geometry, sound and multiplayer notification.

## 8. Cannon damage and repair

### `Hit(int idx)` — RVA `0x178AC88`

The method validates the cannon array and requested index. A negative index is normalized through the existing-cannon selection path. It checks the selected cannon component and its enabled state, decrements the battery's configured cannon count, invokes the cannon's damage/destruction routine, refreshes the battery/ship state and returns the selected index. Invalid or unavailable cannon paths return `-1`.

### `HealAllCannons()` — RVA `0x178AE0C`

Iterates valid cannon components and invokes the cannon repair/mount path for damaged entries, then updates the ship's battery state.

### `HealCannon()` — RVA `0x178AF18`

Searches the cannon array for a valid damaged cannon. When one is found, it invokes `Cannon.MountCannon()`, updates the owning ship's battery appearance/state and returns true. If no eligible damaged cannon exists, it returns false.

## 9. Network firing path

### `NetFire(...)` — RVA `0x178A534`

The method signature from metadata is:
`void NetFire(List<int> firedCannons, int ammoT, bool doubleA, bool onlyRemoveAmmo, int fireAtTargetId, int fireAtTargetParty, float fireAtTargetRelAngle)`.

It receives the exact cannon-index list produced by the local firing path and parameters describing ammo/double state and optional target information. The method contains branches for the local/remote fire path and target-relative geometry. The native body invokes ship lookup, cannon validity and state paths, cannon fire/animation routines and ship-level updates. A complete semantic reconstruction of every branch remains outstanding; do not conflate this method with the local `Fire()` routine.

## 10. Extracted native evidence

The full disassembly files used for this stage are:
- `CannonBattery_Ready_1789c8c.full.asm`
- `CannonBattery_LoadPercent_1789c9c.full.asm`
- `CannonBattery_GetExistingCannons_1789d10.full.asm`
- `CannonBattery_SetDouble_1789dec.full.asm`
- `CannonBattery_IsDouble_1789fc8.full.asm`
- `CannonBattery_SetAmmo_1789fe8.full.asm`
- `CannonBattery_NextAmmo_178a0b4.full.asm`
- `CannonBattery_Fire_178a1f8.full.asm`
- `CannonBattery_NetFire_178a534.full.asm`
- `CannonBattery_Hit_178ac88.full.asm`
- `CannonBattery_HealCannon_178af18.full.asm`
- `CannonBattery_GetRange_178b03c.full.asm`

## Remaining work

- Reconstruct the full `Cannon.Fire` coroutine: projectile prefab selection, spawn transform, trajectory, fuse, collision and impact callback.
- Reconstruct all `NetFire` branches, including remote simulation and ammo-only updates.
- Resolve the exact names of all four ammo enum values.
- Continue into projectile/ballistic classes and damage callback chain.
- Verify battery reload timing and state transitions across `Init`, `Load`, `Unload`, `Update` and `Fire`.

This is a method-level reconstruction from the original binary, not a claim that all cannon/projectile logic is complete.
