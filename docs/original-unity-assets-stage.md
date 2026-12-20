# Original XAPK — Unity resource reconstruction stage

Target: The Pirate: Caribbean Hunt 10.3.1, original XAPK only. No modified APK was read or used in this stage.

## Work performed

1. Extracted the original XAPK into its base APK and Android ABI splits.
2. Unpacked the base APK Unity data directory.
3. Located seven Unity split-file groups and concatenated their numbered parts in numeric order.
4. Added a reusable standard-library Python tool to reproduce this operation and emit a SHA-256 inventory.
5. Added unit tests for numeric part ordering and detection of missing split segments.

## Results

- Original Unity `assets/bin/Data` directory: 1,653 physical files.
- Ordinary files: 1,626.
- Split groups: 7, comprising 27 split segments.
- Reconstructed logical files: all 7 groups; no missing or non-contiguous segment indices.
- Logical inventory entries after reconstruction: 1,633 (1,626 ordinary + 7 reconstructed).
- Classification of the logical inventory: 301 Unity resource streams, 20 named serialized-asset candidates, 1,312 opaque/unidentified data files.
- Reconstructed outputs: `globalgamemanagers.assets`, `level4`, `level5`, `sharedassets0.assets`, `sharedassets1.assets`, `sharedassets4.assets`, `sharedassets8.assets`.
- The reconstructed serialized-asset candidates carry Unity 6 engine string `6000.3.21f1`; the serialized-file header version field is 22.

## Interpretation

The split reconstruction itself completed cleanly. This is a structural recovery step only: concatenating split segments does not decode Unity object records, scenes, prefabs, textures, audio clips, or ScriptableObjects. The 1,312 opaque files remain unclassified at the object level. No claim is made that all hashed files are bundles or that their payloads are encrypted.

## Next step

Run a Unity serialized-file/AssetBundle parser compatible with Unity 6 / serialized-file version 22 against the reconstructed files and the standalone hashed files. Export object inventories first (class ID, path ID, name, size, source file), then extract selected assets (scenes, prefabs, textures, audio, text and ScriptableObjects). Keep source paths and hashes in every export so each object can be traced back to the original XAPK.
