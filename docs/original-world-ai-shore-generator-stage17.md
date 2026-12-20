# World AI and simulation: ShoreGenerator ground, mesh and palm pipeline (stage 17)

## Scope and evidence

Target: The Pirate: Caribbean Hunt 10.3.1, ARM64 IL2CPP.

Primary evidence inspected:
- `dump.cs` class declaration for `ShoreGenerator` (TypeDefIndex 3388), including field offsets and method RVAs.
- Original `libil2cpp.so` native disassembly:
  - `GenerateGround`: `0x1776404–0x1776C0C`
  - `UpdateMesh`: `0x1776C0C–0x1776E04`
  - `UpdateMeshCollider`: `0x1776E04–0x1776EFC`
  - `GeneratePalms`: `0x1776EFC–0x1776F50`

The address ranges are bounded by the next method entry in metadata. This report separates managed metadata facts from direct native observations. Unresolved helper targets remain numeric.

## 1. ShoreGenerator managed layout

| Offset | Field | Type |
|---:|---|---|
| `0x20` | `palmGenerator` | GameObject |
| `0x28` | `segmentX` | int |
| `0x2C` | `segmentZ` | int |
| `0x30` | `sizeX` | float |
| `0x34` | `sizeZ` | float |
| `0x38` | `center` | Vector2 |
| `0x40` | `scaleXZ` | float |
| `0x44` | `scale` | float |
| `0x48` | `scaleR` | float |
| `0x4C` | `scaleB` | float |
| `0x50` | `displacement` | float |
| `0x54` | `createTangent` | bool |
| `0x58` | `smooth` | float |
| `0x60` | `hmap` | Texture2D |
| `0x68` | `hmapNoise` | Texture2D |
| `0x70` | `saveName` | string |
| `0x78` | `vertices` | Vector3[] |
| `0x80` | `uv` | Vector2[] |
| `0x88` | `triangles` | int[] |
| `0x90` | `vertX` | int |
| `0x94` | `vertZ` | int |
| `0x98` | `rOffset` | Vector2 |
| `0xA0` | `mesh` | Mesh |

## 2. Method surface and orchestration

Metadata identifies the following methods:
- `GenerateGround(SendMessageParams)` — `0x1776404`
- `UpdateMesh()` — `0x1776C0C`
- `UpdateMeshCollider()` — `0x1776E04`
- `GeneratePalms()` — `0x1776EFC`
- `CastRay(float,bool)` — `0x1776F50`

The `GenerateGround` native body directly calls `UpdateMeshCollider` at `0x1776E04`. It also calls several Unity/IL2CPP helpers and ends by interacting with `palmGenerator` at `this+0x20`. This establishes that ground generation includes a collider-update stage and a palm-generator interaction.

## 3. GenerateGround: grid allocation and traversal

At the start of `GenerateGround`:
- `segmentX` and `segmentZ` are read from `this+0x28` and `this+0x2C`.
- The method derives `vertX` and `vertZ) by adding one to the segment dimensions and stores the pair beginning at `this+0x90`.
- It allocates the `vertices` array at `this+0x78) with `vertX * vertZ` elements.
- It allocates the `uv` array at `this+0x80) with `vertX * vertZ` elements.
- It allocates the `triangles` array at `this+0x88) with `segmentX * segmentZ * 6` integer elements.

The native code then traverses the generated grid with nested loops. It computes normalized coordinate terms using the segment dimensions, reads the configured size values from `this+0x30` and `this+0x34`, and applies center/offset-related values from the instance. It writes vertex and UV data into the allocated arrays with managed-array bounds checks.

Unlike `IslandGenerator`, `ShoreGenerator` has no `perlin` or `waves` boolean fields in its declared layout. It instead has two texture references, `hmap` and `hmapNoise`, plus `scaleXZ`, `scale`, `scaleR`, `scaleB`, and `displacement`. The shoreline generator must therefore be treated as a distinct implementation, not as a copy of the island algorithm.

## 4. Triangle-index construction

The later portion of `GenerateGround` contains nested cell traversal and multiple conditional paths. It reads vertex data from adjacent positions and writes integer indices into the `triangles` array.

The native body includes repeated groups of three integer stores and checks the destination array length before writing. This is consistent with emitting triangle triplets. The method has several height/coordinate comparisons that select between different index patterns.

The exact diagonal-selection predicate and every winding order have not yet been fully transcribed. No claim is made that shoreline cells use the same adaptive threshold as `IslandGenerator`.

## 5. Collider and palm handoff

Near the end of `GenerateGround`:
- A direct branch-and-link call targets `0x1776E04`, the metadata entry for `UpdateMeshCollider`.
- The method reads `palmGenerator` from `this+0x20` and performs null checks before subsequent helper calls.
- The remaining calls include targets `0x3139408`, `0x3135D3C`, `0x3145C5C`, `0x3145D38), and `0x3146804`. These are not assigned Unity API names without additional symbol/signature proof.
- If the incoming `SendMessageParams` object is non-null, a value is written at its offset `+0x30` before return. The managed type's field meaning must be resolved before assigning a semantic label.

`GeneratePalms` at `0x1776EFC` is a separate method, not inlined into the metadata method body. Its small native body performs object/reference checks and invokes a helper path. This stage confirms the distinct palm-generation entry point and its relation to the `palmGenerator` reference, but does not yet reconstruct palm placement density or random distribution.

## 6. UpdateMesh

`UpdateMesh` is a distinct native method at `0x1776C0C). The inspected body accesses the shoreline mesh and generated arrays and calls Unity/IL2CPP helper targets. The declared `createTangent` flag at `this+0x54` is part of the class configuration surface.

The current evidence is sufficient to distinguish the shoreline mesh-application stage from ground-data generation. It is not sufficient to name every helper as a particular Unity Mesh property setter or to claim the exact order of all mesh API calls. A follow-up should resolve the helper targets and compare the call sequence with `IslandGenerator.UpdateMesh`.

## 7. Shoreline versus island generator

| Aspect | IslandGenerator | ShoreGenerator |
|---|---|---|
| Grid dimensions | `segmentX`, `segmentZ` | `segmentX`, `segmentZ` |
| Vertex/UV/index arrays | Yes | Yes |
| Mesh field | `mesh` at `0x98` | `mesh` at `0xA0` |
| Height inputs | `tmpTex`, `hmap`, Perlin/waves flags | `hmap`, `hmapNoise` |
| Shape controls | `square`, `myBase`, `town`, `flipX` | `center`, `scaleXZ`, `rOffset` |
| Smoothing | `smooth` | `smooth` |
| Extra stage | tangent/collider | collider and palm-generator handoff |

Both classes use a grid-backed mesh representation, but their control surfaces differ. Reusing the island's Perlin/wave/edge algorithm for the shore would be an unsupported assumption.

## 8. Current reconstruction boundary

Established:
1. Shoreline ground generation allocates vertex, UV, and triangle arrays from segment dimensions.
2. It traverses the grid and writes vertex/UV data.
3. It has a multi-branch triangle-index construction phase.
4. It directly invokes the separate collider-update method.
5. It interacts with a dedicated palm-generator object.
6. Shoreline and island generation expose different field layouts and controls.

Not yet established:
- Exact height-map and noise texture sampling formulas.
- Exact meaning of `center`, `scaleXZ`, and `rOffset` in every arithmetic path.
- Exact triangle diagonal threshold and winding.
- Exact Unity Mesh helper identities and call order.
- Palm spawn placement and density.
- Runtime equivalence against rendered shore geometry.

This is a native-code reconstruction with metadata correlation, not recovered original C# source.
