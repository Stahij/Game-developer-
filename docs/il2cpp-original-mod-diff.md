# IL2CPP original/mod comparison — 2026-12-20

## Scope

Compared the outputs of Il2CppDumper-Pro 6.7.48 generated from the original XAPK and the modified APK for The Pirate: Caribbean Hunt 10.3.1. The APK/XAPK binaries themselves are not stored in this repository.

## Dumper output comparison

| Output | Original | Modified | Result |
|---|---:|---:|---|
| `dump.cs` | SHA-256 `9bcf6343486d52e609bacc73ad32e93df3e973d93a243e3ac91512145d3057f9` | same | Byte-identical |
| `DummyDll/Assembly-CSharp.dll` | SHA-256 `5109b2cb724e564f7f5850a5b983e68a1b26be43d7d81fad5fffee011e916cfd` | SHA-256 `6b250ab693251736662b9658b00d3f570b74cb6bfca346b575ea6e475ec17175` | Different |
| `script.json` | SHA-256 `aaf9e895d8ab3d6e14e8a03bc7a8577a73e61bb4843bdae0c9c62e8a40cf6e6b` | SHA-256 `9ece2c8c41c7aa6169010c514335854785af4e92682376a297478ca83963bea4` | Different |
| `il2cpp.h` | SHA-256 `386f4c5ab0f96e4f8f6340f1413592c948e1ef33b39bbd6ea41ca016268bca8b` | SHA-256 `06152cd1d39f9c6b156232205b226ab2c73c694db289c945f99c74301286b820` | Different |

The `script.json` arrays `ScriptMethod` (144,000 entries), `ScriptString` (17,801), `ScriptMetadataMethod` (18,253), and `Addresses` (160,096) are identical entry-for-entry. `ScriptMetadata` differs: original has 4,246 entries, modified has 10,636; 4,230 names are shared and identical, with 6,359 names present only in the modified output and none unique to the original. This is a dumper-discovered metadata-pointer difference; it must not automatically be interpreted as 6,359 new game classes or features.

## Native ELF section comparison

Both `libil2cpp.so` files expose matching section virtual addresses and sizes:

| Section | Virtual address | Size | Comparison |
|---|---:|---:|---|
| `.text` | `0x1438d90` | `0x2b6f3c` | Different |
| `.rodata` | `0x848450` | `0x360cfc` | Identical |
| `.data.rel.ro` | `0x3465220` | `0x1a9f18` | Identical |
| `.data` | `0x366ff40` | `0x1debc8` | Different |

For `.text`, 50,874 bytes differ (1.7872% of the section), distributed across 247 contiguous byte-difference runs. SHA-256: original `4071197c2d2379ed5ae039dfec073d180e2266a63b7ee5d7304ff04f8c9626b5`; modified `0ff6894b8a1a35b3136218232c7722ddc63072276dc7f8cd2f7e6520bad571e3`.

For `.data`, 50,907 bytes differ (2.5961%), across 214 contiguous runs. SHA-256: original `f0760746c3bb0e1f249633da412365da5bc6a820ebbed1ed96ebd89be698338c`; modified `4b3a21b7519b9abcd6e4c4ae47e86862b9fdd5db8156c595cf04c2a1036ef3d9`.

The first changed `.text` run begins at VA `0x1438d90`; the first changed `.data` run begins at VA `0x36ceab8`. Full function attribution has not yet been established.

## Interpretation and limits

- The managed declaration dump is identical, so this pass found no differences in the emitted C# type/method declaration text.
- The native executable code and writable data are not identical. This is the strongest evidence so far that the modified APK contains native changes even though the managed declaration dump matches.
- Identical `.rodata` and `.data.rel.ro` indicate those sections are unchanged byte-for-byte.
- The 6,359 additional `ScriptMetadata` records require validation against metadata registration and native references; they may include metadata discovered differently by the dumper.
- Dummy DLLs contain declarations/stubs, not recovered IL2CPP method bodies. No gameplay behavior or specific cheat/mod feature can be attributed from these hashes alone.

## Next analysis step

Load both ARM64 `libil2cpp.so` images into Ghidra using the same analysis settings. Diff functions and basic blocks in the changed `.text` regions, then resolve changed functions against the IL2CPP method-pointer map. Separately inspect the changed `.data` ranges and validate the extra metadata records. Do not label a function as a gameplay modification until its references and control flow support that conclusion.
