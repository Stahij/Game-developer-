# Original XAPK — AssetRipper extraction and Unity project inventory

Target: **The Pirate: Caribbean Hunt 10.3.1**, original XAPK only. No modified APK was used.

## Correct import path

The first AssetRipper attempt loaded only the extracted `assets/bin/Data` directory. It recognized the Unity data files but reported the scripting backend as Unknown and emitted dummy C# files.

The correct import was then prepared from the original XAPK components:
- original base APK contents;
- ARM64 ABI split library directory copied into the APK layout;
- merged into a local analysis-only APK container.

AssetRipper 2.0.0 recognized the Android game structure, Unity version `6000.3.21f1`, and **IL2CPP** scripting backend. Its integrated Cpp2IL initialized metadata version 39, found code registration `0x3465408` and metadata registration `0x3573D98`, mapped 77,933 method pointers, and created the application model.

## AssetRipper processing result

- Exported Unity project: `/mnt/data/original_xapk/AssetRipperExportIL2CPP/ExportedProject`.
- AssetRipper reported 2,722 export items and completed the export.
- Exported Assets directory: 6,642 files including .meta files; 3,388 payload files excluding .meta; 180,629,951 bytes (about 172 MiB).
- 9 Unity scenes.
- 228 prefabs.
- 90 ship prefabs under `Resources/ships`.
- 17 mission prefabs under `Resources/area`.
- 18 sailor prefabs under `Resources/sailors/prefabs`.
- 332 exported audio files (OGG/WAV).
- 25 text/config files under the TextAsset category.
- 511 C# files in the reconstructed Assembly-CSharp script directory.
- Main exported categories: 930 meshes, 451 materials, 149 textures, 59 AudioClip-category files, 968 Resources-category files, and 184 plugin files.

## Build scenes and order

All nine scenes are enabled in the recovered EditorBuildSettings, in this order:

1. `Assets/_Scenes/_Scenes_menu/start.unity`
2. `Assets/_Scenes/_Scenes_menu/mainmenu.unity`
3. `Assets/Plugins/CloudSave/Scenes/CloudSave.unity`
4. `Assets/_Scenes/_Scenes_menu/loading.unity`
5. `Assets/_Scenes/sea.unity`
6. `Assets/_Scenes/_Scenes_menu/MultiStart.unity`
7. `Assets/_Scenes/_Scenes_menu/DailyReward.unity`
8. `Assets/_Scenes/_Scenes_menu/DicePoker.unity`
9. `Assets/_Scenes/TreasureIsland.unity`

## Recovered content domains

The export contains ship models/prefabs, sailor models, mission and area prefabs, ports/towns, UI/game objects, shaders/materials, textures, audio and localization/configuration data.

Examples of mission prefabs include convoy, smuggler, intercept, cargo, attack-town/base, siege, protect-town, help-merchant, capture-ship, side-quest and kill-pirates variants. This list is based on recovered prefab filenames; it does not by itself establish mission scripting behavior.

The Resources tree contains localization tables, ship names, game configuration, quest data and language-specific voice-over audio. TextAsset exports include language files such as English and Russian plus filtering/domain/name lists. Quest resources include `Quests.txt`, `QuestsTemplate.txt` and `QuestsTemplate.Auto.auto`.

## Important decompilation limitation

AssetRipper's IL2CPP initialization succeeded, but its emitted C# files are not a faithful recovery of native method bodies. For example, recovered `Player.GetGold()` returns a default constant in the generated C# file, and `ShipAI` coroutine `MoveNext()` methods return false. These are placeholders/stubs generated during assembly reconstruction. Do not treat these method bodies as original game logic.

The useful output from this stage is:
- recovered type names, fields and method signatures;
- Unity object hierarchy and serialized references;
- scenes, prefabs, meshes, textures, audio and text/config assets;
- IL2CPP method-pointer map for subsequent native analysis.

Actual gameplay logic still needs ARM64 native-code analysis and correlation with the recovered method-pointer metadata.

## Known parser warning

AssetRipper logged one exception while reading asset type 129 in `globalgamemanagers`. It nevertheless completed import, processing and export of all 2,722 export items. Keep this as a localized parser warning; do not characterize the entire package as corrupt.

## Reproducibility

Use `tools/unity_project_inventory.py` on the exported `Assets` directory to generate a JSON inventory. The repository contains no APK/XAPK or extracted copyrighted game assets.
