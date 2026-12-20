# APK/XAPK decompilation baseline

## Inputs

- Original package: `com.homenetgames.pirates_1031.xapk`
- Modified package: `The-Pirate-Caribbean-Hunt-v10-3-1-mod.apk`
- XAPK contains the base APK and ARM64/ARMv7 configuration splits. The first comparison targets the original base APK against the modified APK; ABI splits are inventoried separately.

## First-pass archive comparison

A SHA-256 comparison of ZIP entries in the original base APK and modified APK returned:

| Result | Count |
|---|---:|
| Identical entries | 1,821 |
| Different entries | 273 |
| Only in original | 325 |
| Only in mod | 336 |

The following high-value entries differ:

- `AndroidManifest.xml`
- `classes.dex` through `classes5.dex`
- Multiple Android resources and package assets.

The embedded Audience Network DEX at `assets/audience_network/classes.dex` is identical in both packages.

## Native libraries

The original XAPK provides both ARM64 and ARMv7 native libraries. The mod APK provides ARM64 libraries and adds `libPDALIFE.so`.

The ARM64 file inventory shows size differences in `libunity.so`, `libunitycoherencenative.so`, `libtapjoy.so`, and `libil2cpp.so`. Several other libraries retain the same sizes. A size match is not proof of byte identity; SHA-256 comparison is required before classifying them as identical.

## Decompilation status

The archives have been extracted into a working directory and their ZIP contents inventoried. This is not yet a source-level decompilation.

The current execution environment has Java but does not have JADX, Apktool, baksmali, or an Android build-tools package installed. Network name resolution is unavailable, so those tools cannot currently be fetched from their upstream releases. Therefore no Java/Kotlin source or Smali output is claimed at this stage.

## Next analysis steps

1. Obtain JADX and Apktool in an environment with network access, or provide their standalone JARs/binaries.
2. Decode both manifests and resources; compare package metadata, permissions, components, and resource values.
3. Decompile all DEX files from the original base APK and mod APK; compare class and method implementations.
4. Compare ARM64 native libraries by hash and ELF section, then inspect the added `libPDALIFE.so`.
5. Keep Unity IL2CPP analysis separate from Android Java/Smali analysis. IL2CPP metadata declarations alone do not reveal method bodies.

## Reproducibility

Use `tools/apk_inventory.py original.apk mod.apk --json comparison.json` to reproduce the ZIP-entry comparison. Source APK/XAPK binaries are intentionally not committed to this public repository.
