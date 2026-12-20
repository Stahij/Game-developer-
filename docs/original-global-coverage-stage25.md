# Stage 25 — Global IL2CPP coverage map and accelerated analysis pipeline

## Purpose
The previous workflow followed one subsystem at a time. This stage introduces a reproducible, mutually exclusive first-pass classification of the complete `ScriptMethod` table so subsequent reverse engineering can be prioritized globally.

## First-pass result on original 10.3.1 metadata

| Heuristic category | Method records |
|---|---:|
| Framework / SDK | 119,701 |
| Player / progression | 2,434 |
| Multiplayer | 1,676 |
| Naval / combat | 1,531 |
| Missions / quests | 1,118 |
| Presentation | 1,103 |
| Persistence | 797 |
| World / navigation | 658 |
| Economy / trade | 361 |
| Other game/vendor | 291 |
| Unclassified | 14,330 |
| **Total** | **144,000** |

These are heuristic, non-overlapping buckets, not a verified source-ownership classification. Namespaces and symbols can contain third-party code or generated wrappers. Counts are useful for triage, not proof that all non-framework records are game-authored.

## Acceleration protocol
1. Run the classifier once against the original metadata and preserve generated outputs.
2. Rank candidate classes inside gameplay buckets by method count and cross-subsystem references.
3. Batch-disassemble methods by class and address range, preserving RVA-to-symbol mapping.
4. Build call-graph edges from direct calls and metadata references; prioritize classes connecting multiple gameplay domains.
5. Track every method explicitly: `metadata_only`, `disassembled`, `flow_reconstructed`, `behavior_verified`. A catalogued or disassembled method is not automatically understood.
6. Analyze high-value domains in parallel batches: player/progression, naval/combat, missions, economy, world simulation, persistence and multiplayer. Revisit framework/SDK methods only when a gameplay path depends on them.
7. Validate and commit each batch. Keep generated bulk outputs out of ordinary Git history unless compressed and intentionally attached as artifacts.

## Limitations
The tool does not decompile C# source, infer exact ownership, parse the native binary, or generate pseudocode. It creates a global work queue and coverage baseline. Native method analysis and Unity asset extraction remain separate evidence streams and must be joined by RVA, type and asset references where possible.

## Reproduction
```bash
python -m py_compile tools/build_global_coverage.py
python tools/build_global_coverage.py /path/to/script.json --out build/global-coverage
```
