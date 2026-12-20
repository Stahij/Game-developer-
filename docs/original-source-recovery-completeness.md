# Original game source recovery: complete symbol catalog baseline

Target: **The Pirate: Caribbean Hunt 10.3.1**, original ARM64 IL2CPP build.

## Recovered metadata

Il2CppDumper-Pro parsed the original `libil2cpp.so` and `global-metadata.dat` (metadata version 39). The resulting `script.json` contains:

| Dataset | Entries |
|---|---:|
| Native method symbols | 144,000 |
| Symbols with native addresses | 144,000 |
| Unique method names | 131,195 |
| Type/metadata records | 4,246 |
| String records | 17,801 |
| Metadata method records | 18,253 |
| Approximate declaring-type groups | 2,655 |
| Approximate namespaces | 409 |

The catalog generator writes `methods.tsv`, `types-and-metadata.tsv`, `strings.tsv`, and `summary.json`. All 144,000 method records in this original dump have a non-zero native address.

## Original-source limitation

The original C# source files are not embedded in an IL2CPP APK. IL2CPP conversion removes original comments, local variable names, source file layout and other authoring information. A metadata dump or AssetRipper-generated C# skeleton is **not** original source code and does not contain original method bodies.

The reconstruction path is:
1. Recover all type, field, method, string and metadata records.
2. Map method records to ARM64 native addresses.
3. Disassemble native method bodies from the original `libil2cpp.so`.
4. Reconstruct readable C#-like pseudocode and data flow, preserving native address and evidence for every method.
5. Extract and map Unity assets, scenes, prefabs, materials, audio, textures, meshes and serialized configuration.
6. Track coverage explicitly: recovered, partially understood, unresolved, compiler/runtime/library code.

## Reproducible catalog generation

```bash
python tools/build_original_source_catalog.py original/script.json --out original/source-catalog
```

The tool exits with status 2 if any method record lacks a native address.

## Scope

This is the exhaustive symbol-index milestone, **not** a claim that all 144,000 native methods have already been semantically decompiled. Full semantic recovery requires method-by-method disassembly and analysis. Compiler-generated code, Unity/.NET runtime and third-party SDK code must be separated from game-authored logic. Exact 100% recovery of the original source tree cannot be promised from a compiled IL2CPP binary.
