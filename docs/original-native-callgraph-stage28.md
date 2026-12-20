# Stage 28 — Call-graph extraction from the 869-method native batch

## Evidence processed
Input: the locally generated `native_core_batch.txt` disassembly of the original ARM64 `libil2cpp.so` and the original IL2CPP metadata.

The batch contains 869 method sections and 105,888 decoded instruction lines. Parsing the actual instruction text found:

| Metric | Count |
|---|---:|
| Method sections | 869 |
| ARM64 instruction lines | 105,888 |
| Direct `BL` calls | 14,507 |
| Calls whose target equals another selected method start | 1,180 |
| Calls outside the selected method-start set | 13,327 |

The 1,180 internal edges form the confirmed method-start-to-method-start subset of the batch graph. The remaining calls may target methods outside the batch, runtime helpers, thunks, or addresses not represented by a selected method start. They are not all unresolved failures.

## Highest outgoing call counts
These methods contain the largest number of direct `BL` instructions in the current disassembly slices:

| Method | BL instructions |
|---|---:|
| Mission.GetDescription | 397 |
| Player.GetSaveString | 330 |
| Map.FillMap | 308 |
| Player.LoadFromString | 259 |
| Ship.SetCustomColors | 242 |
| ShipControl.UpdateKeyboard | 229 |
| Map.FillShipsList | 214 |
| Player.PostLoadProcess | 191 |
| Player.StartTrip | 182 |
| Ship.HitHull | 150 |
| Player.Init | 143 |
| Mission.Generate | 140 |
| ShipAI.Update | 137 |
| ShipControl.Update | 121 |
| OpenWorldGenerator.Update | 119 |

High call counts can include Unity/runtime calls and do not alone establish importance or complexity.

## Highest incoming internal edges
Among method starts selected in this batch, the most frequently targeted methods include:

- Map.GetLocation — 50 internal calls.
- ShipControl.GetShip — 48.
- Player.IsInBaseOrTown — 39.
- Ship.IsAlive — 27.
- Player.RaiseChangesCounter — 25.
- SideQuestsManager.GetQuestType — 22.
- Ship.GetCargoCount — 17.
- Ship.IsMultiplayerClient — 17.
- Party.IsAvailable — 16.

These are useful candidate integration points for tracing state flow across map, player, ship, faction and quest systems. They are not yet a complete call graph: only direct `BL` instructions and exact selected method-start matches are counted. Indirect calls, virtual dispatch, metadata invocations and targets outside the selected set require additional resolution.

## Class-level workload in this batch

| Class | Methods | Instructions | BL calls |
|---|---:|---:|---:|
| Player | 262 | 30,634 | 4,054 |
| Ship | 159 | 20,539 | 2,733 |
| SideQuestsManager | 99 | 11,889 | 1,804 |
| ShipControl | 88 | 8,897 | 1,340 |
| Map | 66 | 10,292 | 1,431 |
| ShipsManager | 45 | 4,402 | 536 |
| CannonBattery | 29 | 2,720 | 342 |
| Party | 22 | 1,360 | 173 |
| ShipAI | 21 | 2,340 | 272 |
| OpenWorldGenerator | 23 | 5,199 | 736 |
| Mission | 15 | 5,208 | 760 |
| Cargo | 16 | 1,126 | 158 |
| Weather | 10 | 496 | 59 |
| CannonBall_Mortar | 9 | 596 | 89 |
| MissionManagerNew | 5 | 190 | 20 |

## New automation
`tools/extract_il2cpp_callgraph.py` reads the existing batch markdown and writes:
- `call-edges.csv` — one row per direct `BL` instruction, with source and target addresses and exact selected-target matches;
- `call-graph-summary.json` — method/instruction/call counts, top outgoing methods and top incoming selected targets.

Run:
```bash
python -m py_compile tools/extract_il2cpp_callgraph.py
python tools/extract_il2cpp_callgraph.py native_core_batch.txt --out build/callgraph
```

## Next high-value work
1. Resolve external targets against all 144,000 metadata method addresses, not only the 869 selected starts.
2. Join call edges to class/namespace ownership and field offsets.
3. Trace end-to-end gameplay paths across Player → ShipControl → Ship/ShipAI → ShipsManager and Player/Mission → SideQuestsManager → Map.
4. Repeat the same batch + graph pipeline for economy, save/load, progression and platform integration.
