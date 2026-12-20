# World AI and simulation: managed-field mapping for town and island generation (stage 15)

## Evidence source

This stage maps native object-offset accesses from stages 13–14 to the managed field layout recovered by Il2CppDumper-Pro from the original The Pirate: Caribbean Hunt 10.3.1 ARM64 IL2CPP metadata.

Primary evidence:
- `/mnt/data/dumper_original/dump.cs`: class declarations, field names, types, offsets, method signatures and RVAs.
- `/mnt/data/dumper_original/script.json`: method-address inventory.
- `/mnt/data/original_work/native/libil2cpp.so`: native code analyzed in the preceding stages.

The field names below are metadata-derived. The statement that a native instruction reads or writes a particular field is accepted only where its object base and offset are unambiguous in the disassembly. This stage does not claim that every field is used by every method.

## IslandGenerator managed layout

Class: `IslandGenerator`, TypeDefIndex 3387.

| Offset | Managed field | Type | Relevance to native reconstruction |
|---:|---|---|---|
| `0x20` | `segmentX` | int | Horizontal segment count |
| `0x24` | `segmentZ` | int | Depth segment count |
| `0x28` | `sizeX` | float | X dimension |
| `0x2C` | `sizeZ` | float | Z dimension |
| `0x30` | `scale` | float | Main scale |
| `0x34` | `scaleR` | float | Red channel scale |
| `0x38` | `scaleG` | float | Green channel scale |
| `0x3C` | `scaleB` | float | Blue channel scale |
| `0x40` | `scaleA` | float | Alpha channel scale |
| `0x44` | `displacement` | float | Height displacement parameter |
| `0x48` | `createTangent` | bool | Tangent-generation toggle |
| `0x49` | `square` | bool | Square-shape toggle |
| `0x4A` | `myBase` | bool | Base-generation mode |
| `0x4B` | `town` | bool | Town-related mode |
| `0x4C` | `smooth` | float | Smoothing parameter |
| `0x50` | `perlin` | bool | Perlin mode toggle |
| `0x51` | `waves` | bool | Wave mode toggle |
| `0x54` | `perlinScale` | float | Perlin scale |
| `0x58` | `tmpTex` | Texture2D | Temporary texture |
| `0x60` | `hmap` | Texture2D | Height-map texture |
| `0x68` | `saveName` | string | Save name |
| `0x70` | `seed` | int | Generation seed |
| `0x74` | `changeSeed` | bool | Seed-change toggle |
| `0x78` | `vertices` | Vector3[] | Generated vertex array |
| `0x80` | `uv` | Vector2[] | UV array |
| `0x88` | `triangles` | int[] | Triangle index array |
| `0x90` | `vertX` | int | Vertex grid X count |
| `0x94` | `vertZ` | int | Vertex grid Z count |
| `0x98` | `mesh` | Mesh | Generated mesh |
| `0xA0` | `flipX` | bool | X-axis flip flag |

### Corrected interpretation of stage 14 offsets

The stage 14 accesses at `+0x98` and other nearby offsets are not anonymous data:
- `+0x78`: `vertices`
- `+0x80`: `uv`
- `+0x88`: `triangles`
- `+0x90`: `vertX`
- `+0x94`: `vertZ`
- `+0x98`: `mesh`
- `+0xA0`: `flipX`

This establishes the managed data structures backing the island mesh pipeline. It does not, by itself, reveal the exact vertex-generation formula or triangle winding.

The earlier references to `+0x418`, `+0xC98`, and `+0xCA0` in `UpdateMeshCollider` cannot be assigned to fields in the declared IslandGenerator instance layout above. They may be offsets from another object base or accesses through nested/reference objects; they must not be mislabeled as IslandGenerator fields.

## TownGenerator managed layout

Class: `TownGenerator`, TypeDefIndex 3989.

| Offset | Managed field | Type | Relevance to native reconstruction |
|---:|---|---|---|
| `0x20` | `block` | GameObject | Block prefab/reference |
| `0x28` | `seed` | int | Town generation seed |
| `0x2C` | `scaleRange` | Vector2 | Scale range |
| `0x38` | `root` | GameObject | Root object |
| `0x40` | `flag` | GameObject | Flag object/reference |
| `0x48` | `bank` | GameObject[] | Bank prefab set |
| `0x50` | `wall` | GameObject[] | Wall prefab set |
| `0x58` | `church` | GameObject[] | Church prefab set |
| `0x60` | `side` | GameObject[] | Side/building prefab set |
| `0x68` | `bankSize` | float | Bank dimension |
| `0x6C` | `streetWidth` | float | Street width |
| `0x70` | `floorMin` | int | Minimum floor count |
| `0x74` | `floorMax` | int | Maximum floor count |
| `0x78` | `buildingRow` | int | Building row parameter |
| `0x80` | `posZ` | int[] | Z-position data |
| `0x88` | `posZh` | int[] | Additional Z/height position data |
| `0x90` | `size` | eLocSize | Location size enum |
| `0x94` | `lastR` | int | Last random value/state |
| `0x98` | `rootW` | GameObject | Wall/root object |
| `0xA0` | `rootB` | GameObject | Building/root object |

### Corrected interpretation of stage 14 offsets

The native offsets previously recorded for TownGenerator now map directly:
- `+0x20`: `block`
- `+0x28`: `seed`
- `+0x2C`: `scaleRange`
- `+0x38`: `root`
- `+0x40`: `flag`
- `+0x48`: `bank`
- `+0x50`: `wall`
- `+0x58`: `church`
- `+0x60`: `side`
- `+0x68`: `bankSize`
- `+0x6C`: `streetWidth`
- `+0x70` / `+0x74`: `floorMin` / `floorMax`
- `+0x78`: `buildingRow`
- `+0x80` / `+0x88`: `posZ` / `posZh`
- `+0x90`: `size`
- `+0x94`: `lastR`
- `+0x98` / `+0xA0`: `rootW` / `rootB`

This connects the native procedural settlement routines to explicit prefab arrays, layout parameters, location-size state, and generated root objects.

## Method signatures confirmed by metadata

### TownGenerator

- `InitRandom(): void` — `0x1862738`
- `Init(): void` — `0x1862748`
- `R(int): int` — `0x1863620`
- `R(float): float` — `0x186367C`
- `R(float,float): float` — `0x186368C`
- `S(): float` — `0x1863694`
- `GetY(Vector3): float` — `0x18636A4`
- `CreateChurch(Vector3,float): Vector3` — `0x18637B0`
- `CreateBlock(Vector3,float,bool): Vector3` — `0x1863930`
- `CreateHouse(Vector3,Quaternion,float,int): void` — `0x1863CE8`
- `GetZ(): float` — `0x1863ED8`

### IslandGenerator

- `SetSeed(int): void` — `0x1774BDC`
- `SetGBAS(Vector4): void` — `0x1774BE4`
- `SetHMap(Texture2D): void` — `0x1774BF4`
- `InitRandom(): void` — `0x1774BFC`
- `Init(): void` — `0x1775058`
- `PrepareTexture(): void` — `0x17757C8`
- `UpdateMesh(): void` — `0x1775ACC`
- `UpdateMeshCollider(): void` — `0x1775C80`
- `CreateTangent(Mesh): void` — `0x1775D78`
- `CastRay(float,bool): void` — `0x177624C`

## Reconstruction consequences

### Town generation

The metadata now establishes a concrete configuration surface:
- Prefab collections: `bank`, `wall`, `church`, `side`.
- Spatial/layout values: `bankSize`, `streetWidth`, `floorMin`, `floorMax`, `buildingRow`, `posZ`, `posZh`.
- Scale and location parameters: `scaleRange`, `size`.
- Generated hierarchy references: `root`, `rootW`, `rootB`.

Combined with stage 14's direct native calls from `Init` to `CreateChurch` and `CreateBlock`, the evidence supports a procedural generator driven by prefab arrays and explicit layout parameters. It is not yet possible to state exact building counts or the order in which every prefab category is selected.

### Island generation

The metadata establishes a conventional mesh data model: vertex, UV and triangle arrays, grid dimensions, a Mesh object, texture/height-map references and explicit shape/noise controls. Combined with the stage 14 direct calls from `Init` to `PrepareTexture` and `UpdateMesh`, and from `UpdateMesh` to `CreateTangent`, this supports the following high-level pipeline:

1. Configure dimensions, segment counts, scale, displacement and generation toggles.
2. Prepare texture/height-map data.
3. Populate or update mesh data.
4. Generate tangents when enabled.
5. Update the mesh collider in its separate method.

The exact order of all internal substeps, height-map sampling formula, triangle indexing and collider cooking parameters remain to be recovered from native instructions.

## Explicit limitations

- Metadata provides field names and offsets, not the source-level statements that use them.
- A native offset is not assigned to a managed field unless the object base is established.
- Native helper addresses remain unresolved unless matched to a method or library symbol.
- No original comments or local variable names are recovered.
- This is a field-layout correlation stage, not a claim of complete source reconstruction.
