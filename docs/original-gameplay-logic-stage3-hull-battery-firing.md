# Original gameplay logic recovery — stage 3
## Hull repair, damage quantization, battery/ammunition routing and AI firing

Target binary: original *The Pirate: Caribbean Hunt* 10.3.1, ARM64 IL2CPP.
Evidence: native disassembly of the original `libil2cpp.so`; method addresses are RVAs in the IL2CPP image.

## 1. Damage quantization: `Ship.ProcessDamage`

- RVA: `0x17F2FBC`
- Signature: `float Ship.ProcessDamage(float dam)`

The routine converts the floating-point damage to a signed integer using truncation toward zero, converts that integer back to float, and computes the fractional remainder. It obtains a random float and compares it with the fractional remainder. The result is the truncated integer plus one when the random value is below the fractional remainder; otherwise it is the truncated integer. This is stochastic rounding, not ordinary floor/ceiling rounding.

Equivalent pseudocode (the exact Unity random helper is identified by the call target, not by an inferred source name):
```csharp
float ProcessDamage(float dam)
{
    int whole = (int)dam; // ARM FCVTZS: truncates toward zero
    float fraction = dam - whole;
    return whole + (RandomValue() < fraction ? 1f : 0f);
}
```
For non-negative damage this probabilistically rounds to the nearest integer in expectation. Negative input follows truncation toward zero and the same signed remainder comparison; do not assume floor semantics.

## 2. Hull repair: `Ship.RepairHull`

- RVA: `0x17F6B64`
- Signature: `void Ship.RepairHull(bool left, float val)`
- Uses `Ship.manifest` at offset `0x28`.

The method checks the ship's validity/alive gate, then selects one of the two hull-side values. `left == true` calls the Manifest getter/setter pair at `0x19000F8` / `0x1900104`; `left == false` calls the other pair at `0x19000B4` / `0x19000C0`. It adds `val` to the current side value, clamps the result to that side's maximum hull value, converts it to an integer and writes it back to the manifest. It then updates the hull texture and writes a byte flag 1 at Ship offset `0x66` and integer 51 at offset `0x68`. The semantic names of these two state fields remain unresolved.

## 3. Battery cannon damage: `Ship.HitBatteryCannons`

- RVA: `0x17F58B8`
- Signature: `int Ship.HitBatteryCannons(int b)`

The routine validates the battery collection at `this + 0x140` and the requested index. It calls the selected battery method at `0x178AC88` with argument `-1`, then calls a Manifest method at `0x1902044` with the battery index and the returned value. It returns the first battery method's result. Invalid/missing battery paths return `-1` or enter IL2CPP null/bounds guards. The exact semantic names of the helper methods are not guessed.

## 4. Ammunition selection: `Ship.SetAmmo`

- RVA: `0x17EF1F0`
- Signature: `void Ship.SetAmmo(int dir, int ammo)`

The method indexes the battery collection at offset `0x140`, validates the direction/index and battery reference, and checks the selected battery. It compares the battery's current ammo type (field at battery offset `0x30`) with the requested type. If they differ, it requests the desired ammo through a global ammo/resource manager and validates the result. It then forwards the requested ammo value to the battery method at `0x1789FE8`. Ammo state is owned by the selected battery, not directly by a ship-level ammo field.

## 5. Active battery lookup: `Ship.GetActiveBattery`

- RVA: `0x17F8EF4`
- Signature: `CannonBattery* Ship.GetActiveBattery(int direction)`

It retrieves the indexed battery from the collection at `this + 0x140`, calls a battery state/count method at `0x1789D10`, and returns the battery only when that check yields a value of at least one. Otherwise it returns null. Array length and null checks are explicit.

## 6. Fire eligibility: `Ship.CanFire`

- RVA: `0x17F7BA0`
- Signature: `bool Ship.CanFire(int direction)`

It validates the battery collection and requested direction, retrieves the battery object, checks a battery state through a helper at `0x3138BFC`, and, when that succeeds, forwards to the battery method at `0x1789C8C`. If the battery or index is absent, it returns false or enters the IL2CPP guard path. The semantic names of the battery helpers are unresolved; the routine is a per-direction battery readiness gate, not a generic ship-wide boolean.

## 7. Fire direction mapping: `Ship.GetFireDir`

- RVA: `0x17F7C70`
- Signature: `Vector3 Ship.GetFireDir(int d)`

The method reads transform-derived direction vectors and selects a vector based on the integer direction. Direction 0 uses one vector, direction 1 uses a second vector, direction 3 uses another vector and negates all three components, and direction 2/other values use the default vector path. The enum meanings (port/starboard/front/rear) are not assigned without resolving enum metadata.

## 8. AI fire selection: `ShipAI.Fire`

- RVA: `0x1808418`
- Signature: `void ShipAI.Fire(int dir)`

The routine requires a ship reference at AI offset `0x28`. It reads the ship party field (offset `0x34`) and checks the party through a global party helper. It then forwards the direction to `Ship.Fire` at `0x17F8354`.

A subsequent branch checks a special AI mode. In that branch it checks ammo type 1 (minimum count 11) and sail condition (> 0.5), performs a random check with range 0..2, and may select ammo type 1. Otherwise it checks ammo type 3 and chooses ammo type 0 or 3 based on whether the count is below 11. Numeric ammo enum names remain unresolved; values 1, 3 and threshold 11 are directly visible in the native code.

## 9. Ship firing implementation: `Ship.Fire`

- RVA: `0x17F8354`
- Signature: `void Ship.Fire(int direction)`

This is a substantial method (373 ARM64 instructions in the extracted span), not a thin UI wrapper. The inspected opening section validates the battery collection and direction, checks the selected battery and its readiness, writes the selected direction to ship field `0x54` and sets a state byte at `0x50`, then reads the selected battery's ammo type from offset `0x30`. The remaining body contains cannon selection, firing state/effects and additional paths; its complete extracted assembly is `Ship_Fire_17f8354.full.asm` in the working analysis directory. This stage does not claim every branch has been semantically reconstructed.

## 10. ShipControl battery selection

- RVA: `0x180E864`
- Signature: `bool ShipControl.SetBattery(int a, bool selectActive)`

The method checks multiplayer/authority-related global state and the controlled ship reference at offset `0x20`. It queries the requested battery and other direction slots (numeric directions 0, 1, 2 and 3), checks availability, and selects a valid direction. If the requested direction cannot be used, it follows fallback branches. It updates the controller's selected direction at offset `0x20C`, stores the selected battery reference at `0x210`, and triggers the battery UI update path. It is a control/selection layer; the battery object remains owned by Ship.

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

Do not infer original source identifiers from raw numeric constants.
