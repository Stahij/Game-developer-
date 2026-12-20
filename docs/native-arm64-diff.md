# Native ARM64 comparison — original vs modified 10.3.1

## Inputs and reproducibility

The comparison uses the ARM64 `libil2cpp.so` extracted from the original 10.3.1 XAPK and the modified 10.3.1 APK. APK/XAPK files and extracted game binaries are intentionally not committed.

Tools in this repository:

- `tools/il2cpp_native_diff.py` parses ELF64 little-endian AArch64 section tables, compares selected sections, and emits byte-level ranges with section offsets and virtual addresses.
- `tools/il2cpp_method_map.py` compares Il2CppDumper `script.json` method-address maps and intersects method entries with native changed ranges.

Example:

```bash
python tools/il2cpp_native_diff.py original/libil2cpp.so modified/libil2cpp.so \
  --sections .text il2cpp .data --merge-gap 1 --output native-diff.json
python tools/il2cpp_method_map.py original/script.json modified/script.json \
  --native-diff native-diff.json --output method-map-comparison.json
```

## ELF section comparison

Both ELF files are AArch64 ELF64. The following executable and data sections were compared:

| Section | Virtual address | Size | Result |
|---|---:|---:|---|
| `.text` | `0x1438d90` | 2,846,524 bytes | Different |
| `il2cpp` | `0x16efccc` | 30,863,580 bytes | **Byte-identical** |
| `.data.rel.ro` | `0x3465220` | 1,744,664 bytes | **Byte-identical** |
| `.data` | `0x366ff40` | 1,960,904 bytes | Different |

The `.text` section contains 50,874 changed bytes out of 2,846,524. There are 247 raw differing runs, merged into one bounded span when allowing a one-byte unchanged gap:

- start VA: `0x1438d90`
- end VA (exclusive): `0x1445540`
- span length: 51,120 bytes

A spot disassembly at the beginning of this span shows a clear contrast: the modified binary starts with valid AArch64 instructions (`bti`, `adrp`, `add`, `b`, `ret`), while the same offsets in the original produce mostly undecodable or nonsensical instructions under ordinary AArch64 disassembly. This is descriptive only; it does not establish whether the original bytes are encrypted, packed, intentionally obfuscated, or transformed at runtime.

Crucially, the custom `il2cpp` section is also executable (ELF section flags `0x6`) and is byte-identical across the two builds. This section contains the mapped IL2CPP gameplay methods; it is not the same section as the short native `.text` region above.

## Metadata and IL2CPP method maps

The original and modified `global-metadata.dat` files are byte-identical:

- size: 8,735,304 bytes
- SHA-256: `2b0da904ea5c9d8b5a425539c9f95a3387e723f4c3c2ea035f6d3602dfa197d2`

Il2CppDumper-Pro v6.7.48 completed on both binaries using metadata version 39. It emitted 144,000 `ScriptMethod` entries per build. The tool printed protection warnings (`.init_proc` for the original and `JNI_OnLoad` for the modified build), but both runs reached `Done!`.

For the selected gameplay classes, unique method names and mapped addresses match exactly. All method entries in these classes fall inside the byte-identical executable `il2cpp` section:

| Class | Unique methods per build | Raw entries per build | In `il2cpp` |
|---|---:|---:|---:|
| Player | 248 | 262 | 262 |
| Ship | 155 | 159 | 159 |
| ShipControl | 87 | 88 | 88 |
| ShipAI | 21 | 21 | 21 |
| ShipsManager | 42 | 45 | 45 |
| Cargo | 16 | 16 | 16 |
| CargoHold | 44 | 46 | 46 |
| Manifest | 49 | 51 | 51 |
| IndependentMissionShip | 1 | 1 | 1 |
| **Total** | **663** | **689** | **689** |

The raw-entry counts include duplicate method-name entries from overloads/aliases in the Dumper output; the unique-name counts are what the method-map comparison tool reports. The method virtual addresses are unchanged between builds. Since the entire executable `il2cpp` section is byte-identical, the machine-code bytes containing these mapped gameplay methods are also identical.

## What this establishes

1. The mod does **not** replace the IL2CPP gameplay code section: all 30,863,580 bytes of `il2cpp` are identical.
2. The global IL2CPP metadata file is byte-identical.
3. The selected gameplay method names and addresses are unchanged.
4. The observed native code difference is localized to the beginning of `.text`; `.data` also differs, while `.data.rel.ro` is identical.
5. No selected gameplay method entry starts inside the changed `.text` range.

This is strong evidence that the mod's gameplay changes, if any, are not implemented by replacing the compiled bodies of the selected C# gameplay methods. The differing `.text` and `.data` regions still require analysis; they may implement native hooks, altered initialization, runtime patching, or unrelated changes. Their purpose is not yet established.

## Not established / next pass

Not established:

- the semantic purpose of the changed native `.text` region;
- which variables or pointers in `.data` are changed and how they are used;
- whether runtime hooks alter values or behavior of otherwise identical IL2CPP methods;
- whether the mod changes currency, ship statistics, combat, or mission logic in actual gameplay.

Next: map the differing `.data` bytes to referenced globals, disassemble the changed `.text` span as functions, and trace its references into the identical `il2cpp` section. Then validate candidate hooks against the corresponding method call sites. Do not infer gameplay effects from section differences alone.
