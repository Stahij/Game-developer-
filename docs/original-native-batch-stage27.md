# Stage 27 — First large-scale native batch against the original ARM64 library

## Source and execution
This batch was executed locally against the supplied original files:
- `/mnt/data/original_work/native/libil2cpp.so`
- `/mnt/data/dumper_original/script.json`

The input metadata contains 144,000 method records. The batch selected methods from 15 gameplay classes and ran `llvm-objdump` once per occupied 64 KiB address window.

## Measured batch result

| Metric | Result |
|---|---:|
| Selected methods | 869 |
| Occupied native address windows | 14 |
| `llvm-objdump` processes | 14 |
| Decoded ARM64 instruction lines | 105,888 |
| Raw disassembly output | 5,308,979 bytes |

This is a reduction from 869 per-method process launches to 14 window launches for this selection. It does not mean 869 methods have been semantically reconstructed. The output is raw ARM64 disassembly.

## Class coverage

| Class | Method records selected |
|---|---:|
| Player | 262 |
| Ship | 159 |
| SideQuestsManager | 99 |
| ShipControl | 88 |
| Map | 66 |
| ShipsManager | 45 |
| CannonBattery | 29 |
| OpenWorldGenerator | 23 |
| Party | 22 |
| ShipAI | 21 |
| Cargo | 16 |
| Mission | 15 |
| Weather | 10 |
| CannonBall_Mortar | 9 |
| MissionManagerNew | 5 |
| **Total** | **869** |

## Interpretation and limitations
- The batch establishes that the original ARM64 binary and metadata can be processed in grouped address windows.
- The 5.3 MB raw output was generated as a local working artifact and is not duplicated into the Git repository in this report commit.
- The method boundaries are conservatively approximated using the next distinct metadata address and a maximum byte cap. Overlapping or nested metadata entries may result in a truncated range.
- Native instructions still require per-class control-flow, field-offset, call-target and data-flow analysis before behavior can be claimed.
- The next priority is to convert this raw batch into a class-level call graph and semantic summaries, then run equally broad batches for economy, persistence, progression and platform integration.
