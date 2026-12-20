# World AI and simulation: island height-field and mesh construction (stage 16)

## Scope and evidence

Target: The Pirate: Caribbean Hunt 10.3.1, ARM64 IL2CPP.

This stage inspects the actual native instruction ranges:
- `IslandGenerator.Init`: `0x1775058–0x17757C8`
- `IslandGenerator.PrepareTexture`: `0x17757C8–0x1775ACC`

Evidence is cross-checked against the original Il2CppDumper field layout in `dump.cs`. Native helper addresses remain numeric where their managed identity is not proven. Floating-point formulas below are transcribed from visible AArch64 operations; they are not generalized beyond the observed paths.

## 1. Initialization and mesh-array allocation

At entry, `Init` performs one-time class/runtime initialization checks, then calls `PrepareTexture` directly at `0x17750E4`.

The method then derives grid dimensions from the configured segment counts:
- Reads `segmentX` at `this+0x20` and `segmentZ` at `this+0x24`.
- Adds one to each segment dimension and stores the resulting pair at `this+0x90` (`vertX`) and the adjacent `this+0x94` (`vertZ`).
- Allocates `vertices` at `this+0x78` with `vertX * vertZ` elements.
- Allocates `uv` at `this+0x80` with the same `vertX * vertZ` element count.
- Allocates `triangles` at `this+0x88` with `segmentX * segmentZ * 6` integer elements.

The six-index-per-cell allocation is direct arithmetic in the native code: segmentX × segmentZ, then ×3, then ×2. This is consistent with two triangles per grid cell. The exact index winding is determined later in the method.

## 2. Vertex and UV grid traversal

The main grid traversal begins at `0x1775168`.

- The outer loop index is held in `w24` and is checked against `vertX`.
- The inner loop index is held in `w27` and is checked against `vertZ`.
- A linear element index is calculated as `vertX * innerIndex + outerIndex`.
- The code computes normalized coordinates using the configured `sizeX` and `sizeZ`, with half-size offsets. The relevant instance values are read from `this+0x28` and `this+0x2C`.
- The generated vertex position is written into the managed `vertices` array. The X/Z coordinates are derived from normalized grid coordinates scaled by the configured dimensions and shifted around the center; the Y component is produced by the selected height-generation path.
- The UV array receives normalized grid coordinates. The stores target the managed `uv` array at `this+0x80`.

Array indexing and bounds checks are explicit. If a required array is null or an index exceeds the managed array length, execution enters the IL2CPP error/exception path rather than silently continuing.

## 3. Height-generation branches

The vertex loop has distinct paths controlled by managed boolean fields:

### Perlin branch

- The flag at `this+0x50` is `perlin`.
- When enabled, the method derives two normalized sampling coordinates using `perlinScale` at `this+0x54`, grid coordinates, and segment dimensions.
- It calls the native helper at `0x312BA88` with floating-point arguments, then scales the returned value using `scaleR` at `this+0x34`.
- The `square` flag at `this+0x49` selects between the returned noise contribution and a constant 1.0 in this branch.

The helper at `0x312BA88` is not assigned a specific managed method name here. The evidence supports a noise/sample operation because of the inputs and the perlin-controlled call site, but the exact implementation is not proven.

### Height-map branch

When the perlin flag is not enabled, the method reads `tmpTex` at `this+0x58` and invokes a virtual method through its object vtable. It then calls helper `0x313EC88` with the texture and coordinates. The result is tested for a status/validity bit.

If the sample path is valid, the method computes normalized coordinates and calls `0x311EFB8`; the returned sample is scaled using `scale` at `this+0x30`.

When `flipX` at `this+0xA0` is enabled, the X sampling coordinate is reflected using `vertX - 1 - x` before the helper call.

This proves that the height-map branch samples `tmpTex`, and that the X-flip flag affects the sampling coordinate. It does not identify the exact Unity texture sampling API behind helper `0x311EFB8`.

### Wave and edge handling

- The flag at `this+0x51` is `waves`. When enabled, the generated height receives an additional constant contribution in the observed path.
- When waves are disabled, the code applies a boundary condition: points on the outer grid border are assigned zero height in the relevant branch. The tests compare the loop coordinates against `vertX - 2` and `vertZ - 2`, while also checking that both coordinates are nonzero.
- The branch structure therefore distinguishes interior points from the perimeter. It is not correct to assume that every height source is applied uniformly to border vertices.

## 4. Smoothing pass

After the initial vertex pass, the code checks `smooth` at `this+0x4C`. Smoothing is skipped when the value is not positive or when the X dimension is too small.

The smoothing path:
- Computes coefficients from the smoothing value: `1 - smooth` and `smooth * 0.25`.
- Iterates across interior grid positions.
- Reads four neighboring vertex Y values from the `vertices` array.
- Sums those four neighbor heights.
- Writes the updated center height as a weighted blend:
  `newY = oldY * (1 - smooth) + (neighborY0 + neighborY1 + neighborY2 + neighborY3) * (smooth * 0.25)`.

This formula is directly visible in the floating-point instructions at approximately `0x1775400–0x17754BC`. It is a four-neighbor smoothing pass, not an arbitrary claim based only on the field name.

## 5. Triangle-index generation

A later nested traversal reads adjacent vertex heights and builds triangle indices:
- It compares absolute height differences across neighboring vertices.
- It uses a threshold loaded from a global constant address (the constant's semantic name is not established).
- Based on those comparisons, it writes three consecutive indices into the `triangles` array at `this+0x88`.
- The method advances the output cursor by three per emitted triangle and performs managed-array bounds checks before each group of writes.

The native control flow contains multiple branches for selecting which diagonal/triangle arrangement is written. Therefore, triangle construction is adaptive to local height differences rather than a single fixed diagonal for every cell.

The exact threshold value and complete case-to-index ordering are not named in this report. They require decoding the referenced constant and transcribing every branch's writes into a cell-by-cell table.

## 6. PrepareTexture: generated wave/noise texture path

`PrepareTexture` begins at `0x17757C8`.

It obtains texture dimensions by virtual calls through the object referenced by `tmpTex` at `this+0x58`. The returned dimensions are converted to floating-point divisors for normalized grid coordinates.

When `waves` at `this+0x51` is enabled:
- Two nested loops traverse the texture dimensions.
- The method computes normalized coordinate terms and invokes `sinf` repeatedly.
- The calculation combines multiple sine terms, multiplies and squares intermediate values, and scales them with constants loaded from global data.
- The final scalar is passed to helper `0x311ED1C` along with the texture object and integer pixel coordinates.

The repeated sine calls and two-dimensional loop establish a procedural wave-like texture calculation. The exact artistic formula should be preserved from native instructions before being translated into high-level source; this report does not invent a simplified formula.

When `waves` is disabled:
- The method reads `hmap` at `this+0x60`.
- It invokes `0x311EFB8` using normalized texture coordinates.
- It then combines the sampled values with the channel/scale fields at `this+0x34`, `this+0x38), and `this+0x3C`.
- The resulting value is sent to `0x311ED1C` with the current texture coordinates.

The code therefore has separate procedural-wave and height-map texture paths. The helper identity and precise texture write semantics remain unresolved.

## 7. Reconstructed high-level flow

The following pseudocode is intentionally limited to operations proven by the native evidence:

```text
Init:
    PrepareTexture()

    vertX = segmentX + 1
    vertZ = segmentZ + 1

    vertices = new Vector3[vertX * vertZ]
    uv       = new Vector2[vertX * vertZ]
    triangles = new int[segmentX * segmentZ * 6]

    for x in [0, vertX):
        for z in [0, vertZ):
            compute normalized grid coordinates
            compute centered X/Z world coordinates
            if perlin:
                derive noise sample coordinates
                sample noise helper
                apply scaleR and square selection
            else:
                sample tmpTex height map
                account for flipX
                apply scale
            apply waves contribution or perimeter height rule
            store vertex and UV

    if smooth > 0:
        for each interior grid point:
            blend old height with the mean of four neighbors

    for each grid cell:
        compare adjacent vertex heights
        choose one of multiple triangle-index patterns
        write triangle indices
```

This is a structural reconstruction, not compilable original C#. Unity API wrappers and the exact triangle cases are intentionally left unresolved.

## 8. Remaining reverse-engineering work

1. Resolve helper `0x312BA88` and establish its precise noise algorithm.
2. Resolve `0x313EC88` and `0x311EFB8` to determine the exact texture validity/sample semantics.
3. Decode the global threshold used in triangle diagonal selection.
4. Enumerate every triangle-index branch and its exact winding.
5. Inspect `UpdateMesh`, `CreateTangent`, and `UpdateMeshCollider` to trace array handoff into Unity Mesh and collider APIs.
6. Compare this generator with the related `ShoreGenerator` class; do not assume the two algorithms are identical.

## Confidence boundaries

High confidence: dimensions, array sizes, loop dimensions, field offsets, presence of perlin/height-map/waves paths, flipX coordinate reflection, four-neighbor smoothing formula, adaptive triangle branch structure.

Partial confidence: exact semantics of unnamed native helpers and the global triangle threshold.

Not claimed: exact original C# source, exact helper source, every triangle winding, or runtime equivalence.
