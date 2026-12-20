# The Pirate: Caribbean Hunt — world AI coroutine and procedural settlement analysis, stage 12

## Scope

This stage expands the same subsystem into its asynchronous behavior and procedural settlement layer. It inventories the compiler-generated coroutine state machines and their native entry points, then records what can be established from method names, signatures, fields and already inspected ARM64 bodies. It does not relabel unknown enum values or invent unobserved coroutine steps.

## 1. ShipAI coroutine state machines

Unity coroutines are compiled into iterator classes. The gameplay behavior is split between the public method that creates/starts the coroutine and the generated `MoveNext` method that executes its state machine.

| Coroutine | Factory RVA | MoveNext RVA | State-machine class |
|---|---:|---:|---|
| CheckCollision | 0x180647c | 0x1808628 | `ShipAI.<CheckCollision>d__23` |
| CheckDistanceFromStartPoint | 0x1806A64 | 0x1808ACC | `ShipAI.<CheckDistanceFromStartPoint>d__27` |
| CheckEscape | 0x1806404 | 0x1808CE0 | `ShipAI.<CheckEscape>d__29` |
| CheckTarget | 0x1806AF8 | 0x1808FC8 | `ShipAI.<CheckTarget>d__28` |
| StartYielded | 0x1806188 | 0x1809290 | `ShipAI.<StartYielded>d__19` |

Each iterator class also exposes constructor, Dispose, Current and Reset methods. Those are compiler/runtime plumbing; the substantive gameplay state transitions live in MoveNext.

### CheckTarget

Already validated from native analysis:
- AI type 5 follows a special target path.
- Other AI types call `ShipsManager.FindNearestShipEnemyParty`.
- The iterator yields for a randomized 2–5 second interval before scanning again.
- This separates target acquisition cadence from the per-frame `ShipAI.Update` decision loop.

### CheckDistanceFromStartPoint

The factory at `0x1806A64` returns the generated iterator. Its `MoveNext` is at `0x1808ACC`. This coroutine is the asynchronous distance-monitoring path associated with returning to the configured start point. Its precise yield cadence and every exit condition are not yet decoded, so they are not stated as recovered behavior.

### CheckEscape

The factory at `0x1806404` returns the generated iterator; `MoveNext` is at `0x1808CE0`. `SetBehaviour(6)` starts this coroutine and then normalizes the stored AI type to 0. That coupling is confirmed. The complete escape maneuver and termination conditions remain unresolved.

### CheckCollision

The factory at `0x180647C` starts the collision-check iterator; `MoveNext` is at `0x1808628`. It is a separate coroutine from the immediate physics test in `ShipAI.CastFire`. Do not conflate collision monitoring with cannon line-of-fire testing.

## 2. Procedural town generation

### TownGenerator method surface

| Method | RVA | Evidence-backed role |
|---|---:|---|
| Start | 0x1862684 | Unity lifecycle entry |
| StartYielded | 0x18626A4 | Starts delayed initialization coroutine |
| InitRandom | 0x1862738 | Initializes local random state |
| Init | 0x1862748 | Main town initialization |
| R (overloads) | 0x1863620 / 0x186367C / 0x186368C | Random helper overloads |
| S | 0x1863694 | Helper; semantic name unresolved |
| GetY | 0x18636A4 | Height/vertical coordinate helper |
| CreateChurch | 0x18637B0 | Church placement/creation |
| CreateBlock | 0x1863930 | Town block creation |
| CreateHouse | 0x1863CE8 | House creation |
| GetZ | 0x1863ED8 | Depth/coordinate helper |

The town generator is not a single prefab placement function: it has separate initialization, randomization, block, church and house routines. The exact building distribution, block topology, placement constraints and seed lifecycle require further native branch decoding.

### StartYielded coroutine

- Iterator class: `TownGenerator.<StartYielded>d__18`.
- Factory: `0x18626A4`.
- `MoveNext`: `0x1864088`.

The delayed initialization is intentionally separated from the synchronous Start entry point. The full wait sequence and the precise order of `InitRandom` and `Init` within the iterator must be confirmed from its native body before asserting timing details.

## 3. Procedural island mesh generation

### IslandGenerator method surface

| Method | RVA | Evidence-backed role |
|---|---:|---|
| Start | 0x1774BD8 | Unity lifecycle |
| SetSeed | 0x1774BDC | Sets procedural seed |
| SetGBAS | 0x1774BE4 | Sets generation parameter (acronym unresolved) |
| SetHMap | 0x1774BF4 | Sets height-map input |
| InitRandom | 0x1774BFC | Initializes random state |
| Init | 0x1775058 | Initializes island generation |
| PrepareTexture | 0x17757C8 | Prepares texture data |
| UpdateMesh | 0x1775ACC | Builds/updates mesh |
| UpdateMeshCollider | 0x1775C80 | Updates collision mesh |
| CreateTangent | 0x1775D78 | Generates tangent data |
| CastRay | 0x177624C | Ray-based sampling/query |

The method surface establishes a procedural pipeline involving seed input, a height map, texture preparation, mesh generation, collider generation, tangent generation and ray queries. It does not establish the exact height function, vertex topology, texture algorithm or seed-to-output mapping.

## 4. World-generator escort jobs

The world generator has two distinct iterator families:

| Job | Factory RVA | MoveNext RVA | State-machine class |
|---|---:|---:|---|
| JobEscort | 0x17B1F30 | 0x17D455C | `OpenWorldGenerator.<JobEscort>d__61` |
| JobSideQuestEscort | 0x17B1F88 | 0x17D4C2C | `OpenWorldGenerator.<JobSideQuestEscort>d__64` |

These are separate generated state machines, not aliases of one generic escort coroutine. Their separation indicates distinct normal-job and side-quest escort flows. The precise ship assignment, completion, failure and cleanup rules remain to be decoded from both MoveNext bodies.

## 5. Mission manager entry points relevant to world simulation

| Method | RVA |
|---|---:|
| Start | 0x1915DFC |
| StartYielded | 0x1915E1C |
| Rummors | 0x1915E9C |
| AddMission | 0x1915F98 |
| StartYielded.MoveNext | 0x1916120 |

The misspelled identifier `Rummors` is preserved as found in metadata. The method surface confirms that the mission manager has a rumor-related entry point, a mission-add path and a delayed startup coroutine. It does not by itself establish rumor generation rules or mission weighting.

## 6. Integrated world/AI lifecycle

```text
OpenWorld
  └─ OpenWorldGenerator
      ├─ world and location generation
      ├─ OtherShip / CheckShips / CheckPlayerShips
      ├─ JobEscort coroutine
      └─ JobSideQuestEscort coroutine

Map / Location model
  └─ location and mission destination selection

TownGenerator
  ├─ delayed startup
  ├─ seeded random initialization
  ├─ CreateBlock
  ├─ CreateHouse
  └─ CreateChurch

IslandGenerator
  ├─ seed / height-map inputs
  ├─ texture preparation
  ├─ mesh update
  ├─ collider update
  └─ tangent and ray helpers

ShipsManager
  └─ ShipAI
      ├─ CheckTarget coroutine
      ├─ CheckDistanceFromStartPoint coroutine
      ├─ CheckEscape coroutine
      └─ CheckCollision coroutine

MissionManagerNew / SideQuestsManager
  └─ mission and side-quest scheduling
```

This is a subsystem relationship map, not a claim that every arrow is a direct native call.

## 7. Completion matrix

| Component | Current status | Missing evidence |
|---|---|---|
| ShipAI.Update | Partial branch reconstruction | Remaining tail branches and helper targets |
| ShipAI.CheckTarget | Native behavior partly decoded | Full special type-5 path and all cleanup paths |
| ShipAI.CheckDistanceFromStartPoint | Factory/MoveNext located | Yield cadence and full exit predicates |
| ShipAI.CheckEscape | SetBehaviour coupling confirmed | Maneuver, timeout and exit conditions |
| ShipAI.CheckCollision | Factory/MoveNext located | Exact collision tests and effects |
| TownGenerator | Full method surface and generator stages | Seed math, placement rules, distributions |
| IslandGenerator | Full procedural pipeline surface | Vertex/height/texture algorithms |
| Escort jobs | Both coroutine state machines located | Complete success/failure/completion rules |
| MissionManagerNew | Entry points located | Mission creation conditions and weighting |

## Conclusion

This stage extends the world/AI reconstruction into four previously under-described areas: AI coroutines, procedural towns, procedural island mesh generation and escort-job state machines. It is a meaningful expansion of subsystem coverage, but not a declaration of full completion. The next native pass should decode the iterator MoveNext bodies and town/island generator algorithms before the direction can be closed.
