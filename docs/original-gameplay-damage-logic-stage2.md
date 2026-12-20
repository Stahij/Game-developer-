# Original gameplay recovery — hull, sail and crew damage (stage 2)

Target binary: original `The Pirate: Caribbean Hunt 10.3.1`, ARM64 `libil2cpp.so`.
Metadata: original `global-metadata.dat`, IL2CPP metadata v39.
All addresses below are RVAs as emitted by Il2CppDumper-Pro and LLVM objdump.

## Methods covered

| Method | RVA | Evidence |
|---|---:|---|
| `Ship.Hit(float, hpType, eParty)` | `0x17F1698` | full dispatcher disassembly |
| `Ship.HitSail(float, eParty)` | `0x17F187C` | full method disassembly, 0x8D8 bytes |
| `Ship.HitCrew(float, bool, eParty)` | `0x17F2154` | full method disassembly, 0xD8C bytes |
| `Ship.HitHull(float, eParty, bool)` | `0x17F2EE0` | short forwarding thunk |
| `Ship.HitHull(float, eParty, eParty, bool)` | `0x17F301C` | implementation entry |
| `Ship.ProcessDamage(float)` | `0x17F2FBC` | adjacent helper, called by hull damage path |
| `Ship.HullCondition(bool)` | `0x17F1098` | side-specific hull condition helper |
| `Ship.CrewCondition()` | `0x17F11A0` | crew condition helper |

## 1. Damage dispatcher — Ship.Hit

The dispatcher first checks the global game/runtime state and the ship's alive/valid state. It then branches on the numeric `hpType` argument:

- value 1 dispatches to `HitSail(damage, byParty)`;
- value 2 dispatches to `HitCrew(damage, true, byParty)`;
- value 4 dispatches to the hull path, passing the same party as source and hit-by party, with collision flag false;
- other values take a composite path: the incoming damage is divided by 10, then applied to sail, crew (with `reduceByHull=false`) and hull. The hull call passes `fromColl=false`.

For the composite path, the dispatcher checks ship survival and invokes a random-number path; when its returned value is non-positive, it writes the float constant 30.0 to the ship field at offset `0x260`. The semantic name of that field and the precise random-event meaning still need to be resolved from the field metadata and neighboring methods; this report does not label it as a confirmed fire timer.

After damage processing, the dispatcher skips the final notification path for party value `0x33`; otherwise it conditionally invokes a global notification/event method with the ship and party. The exact managed method name for that indirect/global call remains unresolved.

## 2. Sail damage — Ship.HitSail

The method is not a single subtraction from total sail HP. Its native body contains separate processing paths for the two sail sectors and accesses `Manifest.GetSail` at RVA `0x190013C`.

Confirmed structural behavior:

- validates global state and ship/manifest availability;
- reads ship-side/impact information and compares party/source state;
- evaluates sail fold/sector information;
- reads and updates sail manifest values through the `Manifest` accessors;
- uses `Ship.GetLowerSailFold` at `0x17F1658` in the damage path;
- has separate branches for the two sail-side/sector values;
- performs a later ship-alive check and event/notification work.

The method contains float operations and several constants loaded from the native constant pool. Their full semantic interpretation requires resolving the corresponding manifest fields and the neighboring sail-condition methods. The exact final sail damage equation is therefore **not yet certified**.

## 3. Crew damage — Ship.HitCrew

The method has two major processing branches, selected by `reduceByHull`. It reads world-space positions and derives a directional projection relative to the ship, then uses side-specific hull condition.

Confirmed native operations:

- obtains the ship manifest and rejects a missing manifest;
- reads the impact/attacker position and the ship transform position;
- calculates a dot-product-like directional projection from three float components;
- when `reduceByHull` is true, calls `Ship.HullCondition(bool)` at `0x17F1098`, selecting a side from the sign of that projection;
- applies a float expression of the form `(1 - hullCondition) * damage` on that branch;
- compares the resulting damage against a constant threshold;
- uses a distance/range test against another position and a constant squared-distance threshold;
- accesses `Manifest.GetCrew` at `0x19001C4`;
- has separate crew damage paths associated with the two hull sides;
- updates crew manifest state through manifest methods and performs subsequent state/event checks;
- checks ship survival and includes additional party/type-dependent branches.

The disassembly proves side-aware crew damage and hull-condition influence. It does not yet justify assigning names to every constant or reconstructing the complete final crew-loss formula. In particular, the distance threshold and the exact relationship between direct and side-reduced damage remain under analysis.

## 4. Hull damage entry points

`Ship.HitHull(float, eParty, bool)` at `0x17F2EE0` is a forwarding thunk. It rearranges arguments and branches to the four-argument implementation at `0x17F301C`.

This matters: analyzing only `0x17F2EE0` would miss the actual hull-damage body. The implementation is the next target for full formula reconstruction, together with `Ship.ProcessDamage(float)` at `0x17F2FBC`.

## 5. Evidence and confidence

| Finding | Confidence |
|---|---|
| `hpType` dispatch values 1, 2 and 4 | High — direct conditional branches and call targets |
| Composite damage divided by 10 and routed to sail/crew/hull | High — direct FP divide and three calls |
| Crew damage can be reduced using side-specific hull condition | High — explicit call to `HullCondition` and FP arithmetic |
| Crew hit path uses spatial direction and distance checks | High — explicit vector component loads, arithmetic and comparisons |
| Sail damage has sector-specific manifest paths | High — branch structure and `Manifest.GetSail` calls |
| Exact sail/crew damage coefficients and thresholds | Unresolved |
| Semantic name of ship field `+0x260` | Unresolved |
| Exact hull damage and collision formula | Not yet reconstructed |

## Next native-analysis tasks

1. Fully transcribe `Ship.HitHull(float, eParty, eParty, bool)` at `0x17F301C`.
2. Recover `Ship.ProcessDamage(float)` at `0x17F2FBC` and identify its constants and callers.
3. Resolve `Manifest` sail/crew/hull accessors and side-specific field layout.
4. Analyze the matching network-client damage methods to distinguish authoritative local calculations from replicated result application.
5. Only then publish executable C#-like pseudocode with equations and confidence labels.

## Scope note

This is analysis of the original native binary, not a comparison with a modified APK. The disassembly shows what the compiled program executes; labels not backed by metadata or call-site evidence are explicitly left unresolved.
