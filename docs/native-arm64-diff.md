# Native ARM64 comparison — original vs modified 10.3.1

## Inputs and reproducibility

The comparison uses the ARM64 `libil2cpp.so` extracted from the original 10.3.1 XAPK and the modified 10.3.1 APK. APK/XAPK files and extracted game binaries are intentionally not committed.

Tools in this repository:

- `tools/il2cpp_native_diff.py` parses ELF64 little-endian AArch64 section tables, compares selected sections, and emits byte-level ranges with section offsets and virtual addresses.
- `tools/il2cpp_method_map.py` compares Il2CppDumper `script.json` method-address maps and intersects method entries with native changed ranges.

Example:

```bash
python tools/il2cpp_native_diff.py original/libil2cpp.so modified/libil2cpp.so \
  --sections .text --merge-gap 1 --output native-text-diff.json
python tools/il2cpp_method_map.py original/script.json modified/script.json \
  --native-diff native-text-diff.json --output method-map-comparison.json
```

## Native `.text` result

Both ELF files are AArch64 ELF64, and their `.text` sections have the same virtual address (`0x1438d90`) and size (`2,846,524` bytes).

| Metric | Result |
|---|---:|
| Changed bytes | 50,874 |
| `.text` size | 2,846,524 bytes |
| Raw differing runs | 247 |
| Changed span | `0x1438d90`–`0x1445540` (end-exclusive) |
| Changed span length | 51,120 bytes |

The 247 raw runs merge into one region when allowing a one-byte unchanged gap. The `.il2cpp` payload section remains byte-identical according to the prior ELF section inventory. The `.text` difference is therefore localized rather than a wholesale rewrite of the IL2CPP payload.

A spot disassembly at the beginning of the changed span shows a clear contrast: the modified binary starts with valid AArch64 instructions (`bti`, `adrp`, `add`, `b`, `ret`), while the same offsets in the original produce mostly undecodable or nonsensical instructions under ordinary AArch64 disassembly. This observation is descriptive only; it does not yet establish whether the original bytes are encrypted, packed, intentionally obfuscated, or otherwise transformed at runtime.

## IL2CPP method-map comparison

Il2CppDumper-Pro v6.7.48 completed on both binaries using metadata version 39. It emitted `script.json` with 144,000 `ScriptMethod` entries per build. The tool printed protection warnings (`.init_proc` for the original and `JNI_OnLoad` for the modified build), but both runs reached `Done!` and generated output.

For the following gameplay classes, method names/counts and native addresses match exactly between the two `script.json` files:

| Class | Methods in each build | Address changes |
|---|---:|---:|
| Player | 248 | 0 |
| Ship | 155 | 0 |
| ShipControl | 87 | 0 |
| ShipAI | 21 | 0 |
| ShipsManager | 42 | 0 |
| Cargo | 16 | 0 |
| CargoHold | 44 | 0 |
| Manifest | 49 | 0 |
| IndependentMissionShip | 1 | 0 |
| **Total** | **663** | **0** |

No `ScriptMethod` entry from the original map starts inside the changed `.text` range. The selected gameplay methods therefore do not directly explain the changed range, and their mapped entry addresses are unchanged. This does not prove their machine-code bodies are identical outside that range; the next pass must compare bytes at each mapped function address and investigate the changed startup/native region separately.

## Interpretation and next analysis

Established:

1. The mod changes a bounded region at the beginning of `.text`.
2. The modified bytes in the sampled area decode as normal AArch64 instructions; the original bytes do not decode normally at those same offsets.
3. The IL2CPP method maps for the nine selected gameplay classes are unchanged by name and address.
4. No mapped method entry from the original `ScriptMethod` table falls inside the changed span.

Not established:

- the semantic purpose of the changed native region;
- whether original bytes are decrypted/decompressed or patched at runtime;
- whether method bodies outside the changed span are identical;
- whether the mod changes in-game currency, ship statistics, combat, or mission logic.

Next: perform function-aware disassembly of the changed span, identify its control-flow boundaries and references into `.il2cpp`/`.data`, then compare the machine-code windows of the selected gameplay methods at their mapped addresses. Do not infer gameplay effects from the section diff alone.
