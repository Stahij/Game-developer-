# Original XAPK — reverse-engineering worklog

Target: **The Pirate: Caribbean Hunt 10.3.1**, original package `com.homenetgames.pirates_1031.xapk`.

This document intentionally covers the original release only. Modified APKs and binary comparisons are out of scope.

## Package identity and runtime

- Application ID: `com.homenetgames.pirates`
- Version name: `10.3.1`
- Unity version recorded in Android manifest: `6000.3.21f1`
- Minimum SDK: 16
- Target SDK: 35
- Main native ABI supplied: ARM64 (`arm64-v8a`)
- Main game engine: Unity / IL2CPP
- IL2CPP metadata: version 39
- Main native IL2CPP library: `libil2cpp.so` (61,344,032 bytes)
- Unity engine library: `libunity.so` (23,431,568 bytes)

## Extracted original package layout

The original package has been unpacked under the local analysis workspace. The original Unity data directory contains 1,659 files, totaling 115,577,910 bytes in this extraction.

Key files/directories:
- `base/assets/bin/Data/globalgamemanagers` — Unity player/global settings.
- `base/assets/bin/Data/Managed/Metadata/global-metadata.dat` — IL2CPP metadata (8,735,304 bytes).
- `base/assets/bin/Data/Resources/` — Unity resources.
- `base/assets/bin/Data/sharedassets*.assets*` — serialized Unity assets and split data.
- `base/assets/bin/Data/level*` — scene/level data and split segments.
- `arm64/lib/arm64-v8a/` — native engine and plugin libraries.

A preliminary signature scan found that most Unity data files are serialized/opaque at the raw-file level; this is expected for Unity serialized assets and does not mean the content is encrypted. Several files are split segments and must be reconstructed using Unity's bundle/serialized-file layout before parsing.

## Native libraries in the original package

ARM64 native libraries present:
- `libil2cpp.so`
- `libunity.so`
- `libmain.so`
- `libpairipcore.so`
- `libapplovin-native-crash-reporter.so`
- `libtapjoy.so`
- `libunitycoherencenative.so`

The package also includes Android-side integrations for Google Play Billing, AppLovin, ironSource, Tapjoy, Audience Network and Unity services. Their presence in the package does not by itself establish which features are active at runtime.

## IL2CPP managed metadata extraction

Il2CppDumper-Pro 6.7.48 successfully processed the original `libil2cpp.so` and `global-metadata.dat`:
- Metadata version: 39.
- `CodeRegistration`: `0x3465408`.
- `MetadataRegistration`: `0x3573d98`.
- 88 managed images/assemblies emitted.
- `Assembly-CSharp.dll` dummy assembly emitted.
- `dump.cs` emitted (22,646,601 bytes).

The dump is a declaration/metadata reconstruction. It does not contain the original C# source or the IL2CPP native method bodies.

## Initial gameplay-system map from Assembly-CSharp metadata

The original managed metadata exposes these major systems and APIs:

- `Player`: 262 methods; player progression, gold, reputation, missions, town ownership, fleet and world state.
- `Ship`: 159 methods and 121 fields; movement, sails, speed, HP, crew, damage, repairs, firing and ship state.
- `ShipControl`: 88 methods and 88 fields; ship input/control, sail and battery selection, automatic firing.
- `ShipAI`: AI behavior, target selection, collision checks, combat, firing and return-to-start-point behavior.
- `ShipsManager`: ship spawning, lookup, party grouping, enemy selection, boarding and combat target selection.
- `Cargo` and `CargoHold`: cargo values, buying/selling, storage and merchant automation.
- `Manifest`: ship upgrades, guns, ammunition and upgrade pricing.
- `BData`: building production and processing.
- `IndependentMissionShip`: ship missions with mission type, start/earnings/return days and accumulated gold.
- `eIndependentMissionType`: `safeTrade`, `riskyTrade`, `piracy`.

This is a first-pass index of the original game's systems, not yet a behavioral reconstruction.

## Current toolchain status and next work

- Il2CppDumper-Pro 6.7.48 works with the original metadata and native library.
- Cpp2IL 2022.0.7 is too old for metadata version 39; do not use it as the primary extractor.
- Ghidra 12.2 is unpacked locally. This release requires Java 25, while the available compact Java 25 runtime bundle is a JRE rather than a full JDK; headless startup currently stops at JDK discovery. Obtain a full JDK 25 before attempting headless analysis.
- Next: reconstruct/parse the original Unity serialized files and split assets; identify scenes, prefabs, textures, audio, text/localization and ScriptableObjects. Then analyze original ARM64 IL2CPP functions and correlate them with the original method metadata. Keep all findings tied to the original package only.

## Scope rule

Do not spend further analysis steps comparing the original package with a modified APK. Continue decompilation, asset extraction, metadata interpretation and native-code analysis of the original XAPK.
