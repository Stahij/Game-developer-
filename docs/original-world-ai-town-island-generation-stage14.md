# World AI and simulation: town and island generation native reconstruction (stage 14)

## Scope and method

Target: The Pirate: Caribbean Hunt 10.3.1, ARM64 IL2CPP.

This stage directly disassembles the original `/mnt/data/original_work/native/libil2cpp.so` using LLVM objdump and cross-checks method entry addresses and signatures against `/mnt/data/dumper_original/script.json`. Each extraction window ends at the next higher ScriptMethod address (or the explicit next method boundary in the same class). The counts are bounded-window metrics. They must not be interpreted as exact compiler function lengths when a method ends in a tail branch or when metadata omits internal native boundaries.

## Native method inventory

| Method | Entry | Instructions | Direct calls | Conditional branches |
|---|---:|---:|---:|---:|
| TownGenerator.Init | `0x1862748` | 950 | 106 | 141 |
| TownGenerator.R(int) | `0x1863620` | 23 | 1 | 2 |
| TownGenerator.R(float) | `0x186367C` | 4 | 0 | 0 |
| TownGenerator.R(float,float) | `0x186368C` | 2 | 0 | 0 |
| TownGenerator.S | `0x1863694` | 4 | 0 | 0 |
| TownGenerator.GetY | `0x18636A4` | 67 | 5 | 4 |
| TownGenerator.CreateChurch | `0x18637B0` | 96 | 13 | 8 |
| TownGenerator.CreateBlock | `0x1863930` | 238 | 22 | 13 |
| TownGenerator.CreateHouse | `0x1863CE8` | 124 | 14 | 9 |
| TownGenerator.GetZ | `0x1863ED8` | 45 | 4 | 3 |
| IslandGenerator.Init | `0x1775058` | 476 | 23 | 75 |
| IslandGenerator.PrepareTexture | `0x17757C8` | 193 | 10 | 15 |
| IslandGenerator.UpdateMesh | `0x1775ACC` | 109 | 21 | 11 |
| IslandGenerator.UpdateMeshCollider | `0x1775C80` | 62 | 9 | 5 |
| IslandGenerator.CreateTangent | `0x1775D78` | 309 | 14 | 34 |
| IslandGenerator.CastRay | `0x177624C` | 69 | 11 | 5 |

The `R` overloads at `0x186367C` and `0x186368C` are tiny tail-call stubs into shared native helper code; the very short windows are not evidence that their managed semantics are trivial. `TownGenerator.S` loads two floats from the instance at offset `+0x2C` and tail-branches to `0x3131828`. Its exact high-level meaning is unresolved.

## TownGenerator: control-flow evidence

### Init — `0x1862748`

The native body has a large orchestration structure:
- Reads an instance reference at `this+0x58`, checks it for null, reads a count at object offset `+0x18`, and iterates an indexed pointer array beginning at `+0x20`. The loop invokes `0x3139650` on non-null elements.
- Reads instance members at `this+0x28` and `this+0x20`, then invokes helper targets including `0x31316F0` and `0x3139650`.
- Uses multiple instance members at offsets `+0x98`, `+0xA0`, `+0xA8`, and other offsets through the body; several paths perform object/class initialization checks before calls.
- Directly calls the following named methods within the same TownGenerator group:
  - `R(int)` at `0x1863620`
  - `GetY` at `0x18636A4`
  - `CreateChurch` at `0x18637B0`
  - `CreateBlock` at `0x1863930`
- The method ends through a shared return/exception path around `0x1863618–0x186361C`.

This proves that `Init` coordinates multiple generation helpers and iterates at least one managed collection. It does not yet prove the precise settlement layout, number of blocks, or random-selection rules; those require mapping instance offsets to fields and resolving helper targets.

### CreateChurch — `0x18637B0`

- Signature from metadata: returns `UnityEngine.Vector3`; accepts a position and a float length.
- Native body includes calls to `0x1863620` (integer random helper), `0x1B06428`, `0x3135D3C`, `0x3139408`, `0x3139650`, and Unity/IL2CPP support routines.
- Has explicit conditional paths and object checks; it is not a simple direct prefab-instantiation wrapper.
- The native code supports a procedural placement/creation role, but the exact church prefab, orientation rules, and returned coordinate semantics are not named by the machine code alone.

### CreateBlock — `0x1863930`

- Signature from metadata: returns `UnityEngine.Vector3`; accepts position, float length, and bool `full`.
- Direct calls include `0x312AC94`, `0x3131828`, `0x3131868`, `0x3135D3C`, `0x3146344`, and `0x314643C`.
- Reads/writes multiple instance and stack values and has conditional paths; the `full` argument is part of the native input signature.
- No direct `BL` to `CreateHouse` appears in the bounded window. The method's final control flow returns at `0x1863CE0`; the following `CreateHouse` entry is a separate method. Therefore this report does not claim that `CreateBlock` directly calls `CreateHouse`.

### CreateHouse — `0x1863CE8`

- Signature from metadata: void; accepts position, quaternion rotation, float scale, and integer side.
- Direct calls include `0x18E44E8`, `0x1AC2684`, `0x1B06428`, `0x3139408`, `0x3139650`, and `0x31460F0`.
- Accesses instance data at several offsets, including `+0x30`, `+0x40`, `+0x50`, `+0x60`, `+0x70`, `+0x78`, `+0xA0`, and `+0xB8`.
- Its parameters and call structure support a dedicated house-placement/creation operation. The prefab mapping and exact role of the integer `side` remain unresolved.

### GetY and GetZ

- `GetY` at `0x18636A4` and `GetZ` at `0x1863ED8` both call `0x31A50F4` and `0x31A8140`.
- Both perform floating-point work and conditional checks. Their names and signatures indicate coordinate-related helpers, but the precise terrain sampling or transform source behind the helpers is not yet established.
- `S` loads a pair of floats from `this+0x2C`; this is a concrete field access, not a decoded semantic label.

## IslandGenerator: control-flow evidence

### Init — `0x1775058`

- Direct calls include `PrepareTexture` (`0x17757C8`), `UpdateMesh` (`0x1775ACC`), `0x311EFB8`, `0x312BA88`, `0x3131828`, and `0x313EC88`.
- Contains 75 conditional branches in the bounded body, including multiple state/null checks.
- Accesses a wide set of instance offsets, including `+0x20`, `+0x28`, `+0x30`, `+0x40`, `+0x48`, `+0x50`, `+0x58`, `+0x60`, `+0x70`, `+0x78`, `+0x80`, `+0x88`, and `+0x90`.
- The direct calls establish an initialization pipeline that includes texture preparation and mesh update. They do not establish a full height-map algorithm or the meaning of every field.

### PrepareTexture — `0x17757C8`

- Calls `0x311ED1C`, `0x311EFB8`, and `0x345EEA0`, in addition to IL2CPP exception/runtime paths.
- Uses many offsets in the `IslandGenerator` instance and has conditional paths. The method is materially larger than a simple property setter.
- The name plus its direct call structure support a texture-preparation stage. Exact texture format, pixel algorithm, and data flow are not yet recovered.

### UpdateMesh — `0x1775ACC`

- Calls `CreateTangent` at `0x1775D78` directly.
- Also calls mesh-related native targets `0x3118138`, `0x31183D0`, `0x3118518`, `0x3119C84`, `0x3119E88`, `0x311A94C`, `0x311B2C0`, and `0x311B384`.
- This directly connects mesh update to tangent generation and multiple mesh operations. The precise vertex/index/normal data layout is not yet reconstructed.

### UpdateMeshCollider — `0x1775C80`

- Separate method from `UpdateMesh`.
- Calls `0x1A852D4` and `0x313ACFC`, plus runtime helpers.
- Accesses instance offsets `+0x98`, `+0x418`, `+0xC98`, and `+0xCA0`. These offsets are retained as raw evidence until matched to field metadata.
- This confirms a distinct collider-update stage, but does not identify the exact collider cooking/configuration parameters.

### CreateTangent and CastRay

- `CreateTangent` (`0x1775D78`) is a substantial 309-instruction bounded body with 34 conditional branches and calls into mesh-related helpers, including `0x3119170`, `0x3119C38`, `0x3119CE4`, `0x3119DDC`, `0x3119E3C`, and `0x311A8D4`.
- `CastRay` (`0x177624C`) accepts a float and bool in its metadata signature and calls `0x31079CC`, `0x3107A00`, `0x3192A48`, `0x31A5630`, `0x31A8140`, and `0x31A814C`. This is evidence of a ray/terrain-related helper path, but the exact raycast target and resulting height adjustment have not been fully decoded.

## What is established and what remains

Established by direct native evidence:
1. Town initialization iterates a collection and invokes random, coordinate, church, and block helpers.
2. Church, block, and house creation are separate non-trivial native methods with distinct signatures and call structures.
3. Island initialization directly invokes texture preparation and mesh update.
4. Mesh update directly invokes tangent generation and multiple mesh operations.
5. Collider update is a separate stage.
6. The ray helper is a separate method with float/bool inputs and several geometry-related call targets.

Still unresolved:
- Field-offset-to-managed-field mapping for the town and island classes.
- Semantic names and signatures for the remaining native helper targets.
- Full branch predicates, random ranges, and procedural layout rules.
- Height-map sampling, vertex generation, normals/tangents, collider construction, and texture pixel operations.
- Runtime confirmation against generated in-game settlements/islands.

This is an evidence-backed native reconstruction stage, not a claim to have recovered the original C# source or completed the entire world AI subsystem.
