# Stage 29 — resolving native calls against all IL2CPP method metadata

## Scope and method
The Stage 28 graph matched call targets only against the 869 method starts included in the selected disassembly batch. This stage joins the same native BL instructions against the complete original Il2CppDumper ScriptMethod table (144,000 records), so a call into another game or framework method is no longer automatically classified as outside the graph.

The source batch contains 869 selected method sections and 14,507 direct BL instructions. Each call target is checked for an exact address match in the complete metadata address table.

## Results

| Metric | Count |
|---|---:|
| Original ScriptMethod records | 144,000 |
| Unique nonzero metadata addresses | 144,000 |
| Selected native method sections | 869 |
| Direct BL instructions in batch | 14,507 |
| Unique BL target addresses | 902 |
| Calls targeting a selected batch method | 1,180 |
| Calls targeting another metadata method | 4,992 |
| Calls with no exact ScriptMethod address match | 8,335 |
| Unique metadata methods reached | 863 |
| Unique metadata targets outside selected batch | 487 |
| Unique non-metadata target addresses | 39 |

The 1,180 selected-method calls are a subset of the 6,172 calls that resolve to metadata methods. Therefore, 6,172 / 14,507 direct calls (42.5%) have an exact metadata method-start match.

The 8,335 remaining call instructions do not imply 8,335 missing game methods: only 39 distinct target addresses occur in this group. They are likely shared native/runtime entry points, wrappers, or other non-ScriptMethod targets, but their exact identities have not been proven by this address join.

## Most frequently called metadata methods

| Target | Calls |
|---|---:|
| UnityEngine.Object.op_Inequality | 392 |
| UnityEngine.Component.get_transform | 323 |
| System.String.Concat | 286 |
| UnityEngine.Object.op_Equality | 220 |
| System.Int32.ToString | 183 |
| UnityEngine.Component.get_gameObject | 167 |
| UnityEngine.Transform.get_position | 151 |
| UnityEngine.GameObject.SetActive | 126 |
| UnityEngine.Random.Range | 113 |
| UnityEngine.GameObject.get_transform | 113 |
| EncodedInt.op_Implicit | 86 |
| Trl.Get | 84 |
| List<object>.get_Item | 74 |
| System.Int32.Parse | 70 |
| UnityEngine.Renderer.get_material | 60 |

This exposes concrete engine/framework dependencies of the selected gameplay methods. It also shows why raw outgoing BL counts must not be interpreted as calls exclusively to game-owned code.

## Reproducible tool
Added tools/resolve_il2cpp_calls_full_metadata.py. It consumes the original metadata and the Stage 27 disassembly batch and produces:

- full-metadata-call-edges.csv — every parsed direct call with source method, instruction address, target address, resolved metadata method and classification.
- full-metadata-call-graph-summary.json — complete-metadata join counts and top called metadata methods.

Run:

```bash

python -m py_compile tools/resolve_il2cpp_calls_full_metadata.py
python tools/resolve_il2cpp_calls_full_metadata.py script.json native_core_batch.txt --out build/full-callgraph
```

## Limits and next work
This is an exact-address join, not a complete native call graph. It covers direct BL only; it does not resolve BLR, virtual dispatch, function pointers, metadata invokers or calls whose targets are thunks. The current disassembly batch is also only 869 selected methods.

The next useful expansion is to disassemble broader gameplay method groups and merge their call edges, then trace high-value cross-system paths. Candidate paths include Player/PlayerData persistence, Player progression/economy, Mission and SideQuestsManager, and ShipControl/Ship/ShipAI/ShipsManager. Framework calls should remain separately labelled from game-owned methods.
