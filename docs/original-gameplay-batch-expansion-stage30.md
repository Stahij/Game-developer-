# Stage 30 — broad gameplay batch selection for native recovery

## Purpose
The previous native disassembly batch covered 869 methods concentrated in Player, Ship, ShipControl, Map, quests and world simulation. It did not provide a broad, balanced sample of persistence/progression/economy/mission code. Stage 30 adds a reproducible selector that derives class batches directly from the original ScriptMethod metadata, using the existing mutually exclusive heuristic classifier rather than manually guessing class names.

## Batch definitions

| Batch | Classifier buckets | Intended recovery target |
|---|---|---|
| persistence_progression | game_persistence + game_player_progression | save/load, profiles, player state, upgrades and progression |
| economy_trade | game_economy_trade | trade, cargo, market, pricing and goods |
| missions_quests | game_missions_quests | mission generation, contracts, objectives and quest state |
| naval_world | game_naval_combat + game_world_navigation | ships, combat, world map, ports, towns and weather |

The selector emits a JSON manifest with class names, method-record counts, address bounds and up to eight sample symbols per class. Its output is designed to feed the existing batch disassembler by passing the selected class names to `tools/batch_il2cpp_disassembly.py --classes`.

## Important classification caveat
The existing classifier is a prioritization heuristic based on namespace/class-name patterns. It is mutually exclusive, but it does not prove source ownership or semantic purpose. A class can be misbucketed, and methods in generic utility classes can be missed. The manifest preserves this limitation explicitly; it must not be presented as a complete subsystem inventory.

## Reproduction

```bash
python -m py_compile tools/build_global_coverage.py tools/select_gameplay_disassembly_batches.py tools/batch_il2cpp_disassembly.py
python tools/select_gameplay_disassembly_batches.py script.json --groups persistence_progression economy_trade missions_quests naval_world --out build/gameplay-batches.json
```

For a selected group, extract its class names from the manifest and run the batch disassembler against the original `libil2cpp.so` and `script.json`. Keep the resulting large raw disassembly as a build artifact rather than committing multi-megabyte text dumps; commit the manifests, summaries and evidence-based reports.

## Stage 30 outcome
This stage commits the batch-selection automation and establishes four reproducible expansion targets. It does not claim that the new batches have already been disassembled in this repository run: the original APK/native library and ScriptMethod JSON are source inputs and are not present in the current GitHub workflow checkout. Actual counts and native findings must be generated where those original inputs are available.

## Next stage
Run the four generated batches against the original ARM64 library, prioritize persistence/progression and economy/mission paths, then merge their direct-call edges into the full-metadata resolver. Follow with method-level tracing of save/load state transitions and purchase/trade transactions.
