# Original gameplay logic recovery — stage 3
## Hull repair, damage quantization, battery/ammunition routing and AI firing

Target binary: original *The Pirate: Caribbean Hunt* 10.3.1, ARM64 IL2CPP.
Evidence: native disassembly of the original `libil2cpp.so`; method addresses are RVAs in the IL2CPP image.

## 1. Damage quantization: `Ship.ProcessDamage`

- RVA: `0x17F2FBC`
- Signature: `float Ship.ProcessDamage(float dam)`

The routine converts the floating-point damage to a signed integer using truncation toward zero, converts that integer back to float, and computes the fractional remainder:
`fraction = dam - trunc(dam)`.

It then obtains a random float and compares it with the fractional remainder. The returned damage is the truncated integer plus one when the random value is below the fractional remainder; otherwise it is the truncated integer. This is stochastic rounding, not ordinary floor/ceiling rounding.

Equivalent pseudocode (subject to the exact Unity random helper semantics):
```csharp
float ProcessDamage(float dam)
{
    int whole = (int)dam;               // ARM FCVTZS: truncates toward zero
    float fraction = dam - whole;
    return whole + (RandomValue() < fraction ? 1f : 0f);
}
```
For non-negative damage this probabilistically rounds to the nearest integer in expectation while preserving fractional damage over repeated events. Negative input behavior follows truncation toward zero and the same signed remainder comparison; do not assume floor semantics.

## 2. Hull repair: `Ship.RepairHull`

- RVA: `0x17F6B64`
- Signature: `void Ship.RepairHull(bool left, float val)`
- Uses `Ship.manifest` at offset `0x28`.

The method first checks the ship's validity/alive gate. It selects one of the two hull-side values:
- `left == true`: calls Manifest's right-side getter/setter pair at `0x19000F8` / `0x1900104`.
- `left == false`: calls the other hull-side getter/setter pair at `0x19000B4` / `0x19000C0`.

It adds `val` to the current side value, clamps the result to the side's maximum hull value, converts it to an integer and writes it back to the manifest. It then updates the hull texture and sets ship state fields at offsets `0x66` and `0x68` (byte flag 1 and integer 51). The meaning of those two state fields should be resolved from the class metadata before assigning semantic names.

## 3. Battery cannon damage: `Ship.HitBatteryCannons`

- RVA: `0x17F58B8`
- Signature: `int Ship.HitBatteryCannons(int b)`

The routine:
1. Checks the battery array at `this + 0x140` and validates the requested index.
2. Gets the selected battery object and calls a battery method with `-1` (the native call at `0x178AC88`), returning the resulting count/value.
3. Resolves the ship manifest and calls a Manifest method at `0x1902044` with the battery index and the returned value.
4. Returns the first battery method's result; invalid/missing battery paths return `-1` or fail through IL2CPP null/bounds checks.

The exact semantic name of the battery method at `0x178AC88` and manifest method at `0x1902044` is intentionally not guessed here. Resolve them against the method catalog before describing this as a specific cannon-count formula.

## 4. Ammunition selection: `Ship.SetAmmo`

- RVA: `0x17EF1F0`
- Signature: `void Ship.SetAmmo(int dir, int ammo)`

The method indexes the ship battery collection at offset `0x140`, validates the direction/index and battery reference, and checks whether the selected battery is active/usable. It compares the battery's current ammo type (field at battery offset `0x30`) with the requested ammo type. If they differ, it asks a global ammo/resource manager for the requested ammo and validates the result before proceeding. It then forwards the requested ammo value to the battery method at `0x1789FE8`. This is not a direct write to a ship-level ammo field: the selected battery owns the resulting ammo state.

## 5. Active battery lookup: `Ship.GetActiveBattery`

- RVA: `0x17F8EF4`
- Signature: `CannonBattery* Ship.GetActiveBattery(int direction)`

It retrieves the indexed battery from the collection at `this + 0x140`, calls a battery state/count method at `0x1789D10`, and returns the battery only when that check yields a value of at least one. Otherwise it returns null. The array length and null checks are explicit.

## 6. Fire eligibility: `Ship.CanFire`

- RVA: `0x17F7BA0`
- Signature: `bool Ship.CanFire(int direction)`

It checks the battery collection, validates the direction index and battery reference, invokes a battery readiness/availability method at `0x1789C8C`, then invokes a second battery method at `0x1789C8C`'s adjacent call path (the disassembly shows a separate call to `0x1789C8C` only after the first availability check; the returned boolean is forwarded through `0x1789C8C`/helper path). The exact native target used for the final return is `0x1789C8C`? Do not treat the high-level name as resolved until the method catalog is cross-referenced. Null and out-of-range cases follow IL2CPP guard paths.

## 7. Fire direction mapping: `Ship.GetFireDir`

- RVA: `0x17F7C70`
- Signature: `Vector3 Ship.GetFireDir(int d)`

The method reads the ship transform position/rotation data and selects a direction vector based on the integer direction:
- direction 0: uses one local direction vector;
- direction 1: uses a second vector;
- direction 3: uses another vector and negates all three components;
- direction 2 and other values use the default vector path.
The enum meanings (port/starboard/front/rear) are not assigned without resolving the corresponding enum metadata.

## 8. AI fire selection: `ShipAI.Fire`

- RVA: `0x1808418`
- Signature: `void ShipAI.Fire(int dir)`

The routine requires a ship reference at AI offset `0x28`. It reads the ship party field (offset `0x34`) and checks the party through a global party/permission helper. It then forwards the direction to `Ship.Fire` at `0x17F8354`.

After firing, the AI checks whether a particular special mode is active. In that branch it checks ammo availability for ammo type 1 (minimum count 11) and sail condition (> 0.5), performs a random check with range 0..2, and may select ammo type 1. Otherwise it checks ammo type 3 and chooses type 0 or 3 based on whether the count is below 11. The exact semantic names for ammo enum values remain unresolved; the constants 1, 3 and threshold 11 are directly visible in the native code.

## 9. Ship firing implementation: `Ship.Fire`

- RVA: `0x17F8354`
- Signature: `void Ship.Fire(int direction)`

This is a substantial method (roughly 373 ARM64 instructions in the extracted span), not a thin UI wrapper. The first part:
- validates the battery collection and requested direction;
- checks the selected battery and its readiness;
- writes selected direction to ship field `0x54` and sets a state byte at `0x50`;
- reads the selected battery's ammo type from offset `0x30`;
- continues into firing/cannon selection, state updates and effects/network paths.

The full method body is preserved in the local extraction `Ship_Fire_17f8354.full.asm`. This report does not claim every branch in that 373-instruction routine has been semantically reconstructed.

## 10. ShipControl battery selection

- RVA: `0x180E864`
- Signature: `bool ShipControl.SetBattery(int a, bool selectActive)`

The control method first checks multiplayer/authority-related global state and the controlled ship reference at offset `0x20`. It queries the selected battery and additional battery directions (including numeric directions 0, 1, 2 and 3), checks battery availability, and selects a valid direction. If the requested direction cannot be used, it follows fallback branches. It updates the UI/controller's selected direction at offset `0x20C`, stores the selected battery reference at `0x210`, and triggers the battery UI update path. This method is a control/selection layer; the battery object remains on the Ship.

## Confidence and unresolved items

High-confidence observations:
- `ProcessDamage` uses probabilistic rounding of fractional damage.
- `RepairHull` modifies one manifest hull side and clamps it to that side's maximum.
- `SetAmmo` routes ammo changes through the selected battery object.
- `GetActiveBattery` filters the selected battery through a battery-state/count check.
- `ShipAI.Fire` delegates actual firing to `Ship.Fire` and contains ammo-selection branches.

Still unresolved:
- Semantic names of several battery and manifest helper methods.
- Numeric direction and ammo enum names.
- Full per-cannon firing sequence, projectile creation, reload/cooldown and multiplayer replication details.
- Exact meaning of Ship fields at offsets `0x50`, `0x54`, `0x66`, `0x68`.

All unresolved semantics must be cross-referenced against the complete Il2CppDumper method catalog and adjacent call sites. Do not infer original source identifiers from raw numeric constants.
