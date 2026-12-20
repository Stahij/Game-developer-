# Original game reconstruction — global subsystem inventory (stage 7)

Target: *The Pirate: Caribbean Hunt* 10.3.1, original ARM64 IL2CPP metadata.

This milestone changes the analysis scope from one gameplay feature at a time to a global inventory of the executable. The original Il2CppDumper-Pro `script.json` was scanned across all 144,000 method records. The indexes below are keyword-based discovery views; buckets intentionally overlap and their counts must not be added together. They are not counts of fully reconstructed methods.

## Global coverage in metadata

- Method records: **144,000**
- Records with native addresses: **144,000**
- Unique method symbols: **131,195**
- Metadata/type records: **4,246**
- String records: **17,801**
- Metadata method records: **18,253**

## Subsystem discovery map

| Subsystem | Matching method records |
|---|---:|
| Player progression | 2,713 |
| Ships and naval systems | 1,771 |
| World and navigation | 4,673 |
| Missions and quests | 4,238 |
| Economy and trade | 2,773 |
| Combat and damage | 859 |
| Save and cloud | 2,178 |
| Multiplayer and networking | 5,114 |
| UI and menus | 28,267 |
| Audio and visuals | 3,974 |
| World AI and targeting | 12,702 |

These are broad name-token matches. They include framework methods and generated iterator/helper classes where names contain matching terms. They are a navigation aid for global reverse engineering, not a clean count of game-authored code.

## Generated indexes

Run:

```bash
python tools/build_game_subsystem_indexes.py original/script.json --out original/subsystem-indexes
```

Outputs:
- `all-methods.tsv`: every recovered method record with RVA, symbol, signature, type signature and class-name guess.
- `player_progression.tsv`
- `ships_naval.tsv`
- `world_navigation.tsv`
- `missions_quests.tsv`
- `economy_trade.tsv`
- `combat_damage.tsv`
- `save_cloud.tsv`
- `multiplayer.tsv`
- `ui_menu.tsv`
- `audio_visual.tsv`
- `world_ai.tsv`
- `subsystem-summary.json`: counts and top class-name guesses for each discovery bucket.

## Global reverse-engineering workstreams

The next analysis batches must cover the entire game, not remain in the naval combat subsystem:

1. **Core state and persistence:** Player, profile, save/load, cloud save, serialization, settings and progression.
2. **World simulation:** map, locations, islands, towns, ports, ship movement, weather, wind and world state.
3. **Missions and narrative:** mission manager, mission subclasses, objectives, rewards, victory/failure and mission transitions.
4. **Economy:** cargo, trade, prices, inventory, ship purchase/upgrades, port services and resource flows.
5. **Naval simulation:** ship, manifest, crew, sails, batteries, cannons, collision, projectiles, AI and combat.
6. **Multiplayer:** session lifecycle, room/lobby, authority, replication, RPC/event dispatch, remote entity synchronization.
7. **Presentation:** menus, HUD, UI state, camera, animation, effects, sound and localization.
8. **Platform/integration:** ads, purchases, analytics, cloud SDK, Android bridge and third-party packages; distinguish these from game-authored code.

## Required analysis standard

For each subsystem, create:
- class/field/method inventory;
- method call graph and cross-subsystem edges;
- complete native disassembly coverage for methods with native bodies;
- reconstructed pseudocode for meaningful game methods;
- data-flow notes for serialized assets and runtime state;
- unresolved questions and confidence labels;
- tests for parsers, address mapping and reconstructed algorithms.

The current combat reports remain valid focused work, but they represent only one workstream. No claim is made that the other ten workstreams have already been semantically decompiled. The purpose of this global inventory is to prevent further narrow, isolated progress reports and to drive larger cross-system batches.
