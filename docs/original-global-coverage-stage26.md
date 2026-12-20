# Stage 26 — Global coverage correction and batch disassembly

## Corrected baseline
A validation pass found two issues in Stage 25: namespace/class parsing was offset for common `Namespace.Class$$Method` symbols, and TSV/newline separators were escaped twice. The classifier now parses the declaring class from the segment after the final namespace separator and writes standard tab/newline delimiters.

The original metadata was independently processed locally: 144,000 method records, all 144,000 with native addresses. The revised mutually exclusive heuristic buckets are: framework/SDK 119,728; player/progression 2,168; multiplayer 1,626; naval/combat 1,464; missions/quests 1,120; presentation 1,034; persistence 698; economy/trade 331; world/navigation 552; other game/vendor 355; unclassified 14,924. These are prioritization buckets, not verified source ownership or semantic recovery.

## Batch native disassembly
Added `tools/batch_il2cpp_disassembly.py`. It groups selected classes into 64 KiB native-address windows and launches one `llvm-objdump` process per occupied window, then slices instruction lines into method ranges using the next known metadata address and a maximum-byte cap. This reduces process startup overhead compared with one objdump process per method.

Example:

```bash
python -m py_compile tools/build_global_coverage.py tools/batch_il2cpp_disassembly.py
python tools/batch_il2cpp_disassembly.py libil2cpp.so script.json --classes Ship ShipControl ShipAI ShipsManager Player --out build/native-core-batch.txt
```

The result is raw ARM64 disassembly, not reconstructed C# or verified behavior. Bounded method ranges may be truncated where metadata entries overlap or nested methods share nearby addresses; empty ranges are marked explicitly.
