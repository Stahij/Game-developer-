# World AI and simulation: native coroutine and procedural-generation audit (stage 13)

## Scope and evidence

This stage continues the original The Pirate: Caribbean Hunt 10.3.1 ARM64 IL2CPP analysis. It does not change the target game or branch.

Source artifacts inspected in the analysis environment:
- `/mnt/data/dumper_original/script.json` — Il2CppDumper-Pro method-address inventory.
- `/mnt/data/original_work/native/libil2cpp.so` — original ARM64 native library.
- Disassembly generated with LLVM `llvm-objdump` for the method-address windows listed below.

The address windows start at the exact metadata method address and end at the next distinct ScriptMethod address, capped at 0x3000 bytes. Therefore the instruction counts below are counts in those bounded windows, not proof of exact compiler function extents. Calls to IL2CPP runtime helpers are included and are not interpreted as game-specific behavior without further evidence.

## Extracted method windows

| Method | Address | Instructions | BL calls | Branch instructions |
|---|---:|---:|---:|---:|
| ShipAI CheckCollision MoveNext | `0x1808628` | 278 | 34 | 25 |
| ShipAI CheckDistanceFromStartPoint MoveNext | `0x1808ACC` | 114 | 13 | 12 |
| ShipAI CheckEscape MoveNext | `0x1808CE0` | 167 | 23 | 26 |
| ShipAI CheckTarget MoveNext | `0x1808FC8` | 159 | 26 | 16 |
| ShipAI StartYielded MoveNext | `0x1809290` | 195 | 36 | 28 |
| TownGenerator Init | `0x1862748` | 950 | 106 | 141 |
| TownGenerator CreateChurch | `0x18637B0` | 96 | 13 | 8 |
| TownGenerator CreateBlock | `0x1863930` | 238 | 22 | 13 |
| TownGenerator CreateHouse | `0x1863CE8` | 124 | 14 | 9 |
| IslandGenerator Init | `0x1775058` | 476 | 23 | 75 |
| IslandGenerator UpdateMesh | `0x1775ACC` | 109 | 21 | 11 |
| OpenWorldGenerator JobEscort MoveNext | `0x17D455C` | 369 | 55 | 47 |
| OpenWorldGenerator JobSideQuestEscort MoveNext | `0x17D4C2C` | 408 | 64 | 55 |
| MissionManagerNew StartYielded MoveNext | `0x1916120` | 73 | 11 | 12 |

These are 14 independently targeted method windows. Counts are mechanical disassembly metrics, not recovered source-line counts.

## Evidence-backed observations

### ShipAI coroutine state machines

The five coroutine bodies above are separate native state-machine methods, distinct from their coroutine factory methods.

- `CheckCollision.MoveNext` reads the iterator state at object offset `+0x10`, branches on states 0, 1, and 2, and stores `-1` when transitioning out of an active state. The body reads the captured ShipAI reference at `+0x20`, calls `ShipAI.IsOnDuty` at `0x1806BC8`, and follows with ship/reference and numeric checks. The inspected instructions also read ship fields at offsets `+0x11C`, `+0x124`, and `+0x1A0`. This supports a collision/distance-related coroutine with stateful yield/resume behavior; it does not by itself identify every compared field's semantic name.
- `CheckDistanceFromStartPoint.MoveNext` calls `IsOnDuty` at `0x1806BC8`, performs multiple helper calls on the captured AI/ship object, and contains explicit conditional branches. The method name and captured object context support its role as the distance-from-start-point coroutine, but the exact threshold and completion semantics require resolving the called helpers and constants.
- `CheckEscape.MoveNext` is a distinct state machine with its own state dispatch, calls and branches. This confirms a separate escape coroutine implementation; it is not evidence that the full escape decision policy has been recovered.
- `CheckTarget.MoveNext` calls `IsOnDuty` at `0x1806BC8` and the steering/helper routine at `0x17FF430`. This corroborates the previously indexed target-check path. The full target selection and timing policy remain only partially reconstructed.
- `StartYielded.MoveNext` is a separate startup coroutine with its own state machine and calls into world/ship helpers. Its full sequencing is not yet reconstructed.

### Procedural settlement generation

- `TownGenerator.Init` is a large native body (950 instructions in the bounded window) with 106 direct calls and 141 branch instructions. This is consistent with an orchestration method rather than a trivial wrapper. It is the next high-value target for resolving the town-generation pipeline.
- `CreateChurch`, `CreateBlock`, and `CreateHouse` are separate methods with their own native bodies and calls. The existence of these independent routines is supported by metadata and native code. Their precise placement rules, prefab selection, and randomization are not asserted here because the called helpers and data fields have not yet been fully resolved.
- `IslandGenerator.Init` contains 476 instructions in its bounded window and a substantial conditional structure (75 branch instructions). `UpdateMesh` is a separate method at `0x1775ACC`. The metadata inventory also identifies `PrepareTexture`, `UpdateMeshCollider`, `CreateTangent`, and `CastRay`; these were not fully analyzed in this stage.

### Escort job state machines

- `OpenWorldGenerator.JobEscort.MoveNext` and `JobSideQuestEscort.MoveNext` are separate coroutine state machines at `0x17D455C` and `0x17D4C2C`.
- Their bounded windows contain 369 and 408 instructions respectively, with 55/64 direct calls and 47/55 branch instructions. This is enough to establish that both are non-trivial state machines, but not enough to claim their complete gameplay logic has been decoded.
- `MissionManagerNew.StartYielded.MoveNext` is a separate, smaller state machine. Its body calls `MissionManagerNew.AddMission` at `0x1915F98`; this directly connects the startup coroutine to the mission-addition method, without establishing the complete mission scheduling policy.

## Reconstruction status

Completed in this stage:
1. Extracted native ARM64 instruction windows for 14 selected methods from the original `libil2cpp.so`.
2. Cross-checked their start addresses against the method-address inventory.
3. Recorded instruction/call/branch counts and conservative observations tied to visible call targets, field offsets, and branches.
4. Distinguished metadata identity and native evidence from source-level interpretation.

Not completed:
- Full control-flow graphs and branch-condition naming for every method.
- Semantic resolution of the called helper functions and captured fields.
- Complete C#-like pseudocode for the coroutine bodies.
- Full procedural-generation reconstruction, including random distributions, prefab choice, and terrain/settlement placement.
- Validation against in-game runtime traces.

No claim is made that this stage recovers the original C# source. The output is a bounded native-code audit that narrows the next reverse-engineering targets.
