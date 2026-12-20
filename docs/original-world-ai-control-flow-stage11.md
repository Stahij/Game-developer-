# The Pirate: Caribbean Hunt — world AI native reconstruction, stage 11

## Purpose

This stage reconstructs selected high-value branches directly from the original ARM64 instruction stream. It narrows the broad stage-10 inventory into evidence-backed pseudocode for three per-frame controllers: `ShipAI.Update`, `OpenWorldGenerator.Update`, and the initial population/map setup in `Map.FillMap`.

Source: original ARM64 `libil2cpp.so`, metadata-matched disassembly at the RVAs below. Addresses are RVAs. Unity/IL2CPP helper calls whose managed names were not resolved are described by their observable effect only.

---

## 1. ShipAI.Update — recovered decision flow

**Method RVA:** `0x1806D18`  
**Relevant object fields:** ship `+0x28`, AI type `+0x30`, ready `+0x34`, timer `+0x38`, follow/avoid `+0x44/+0x48`, back-to-start `+0x74`, boarding-fight `+0x7C`.

### 1.1 Entry and validity gate

The method performs IL2CPP class initialization, then obtains `this.ship`. A null ship exits immediately. It calls the ship's hull/health predicate (native target `0x17F2EEC`); a true result takes the early branch around the main behavior logic.

This means the AI update is guarded by both a non-null ship reference and a ship-state check before behavior decisions proceed.

### 1.2 Type-2 movement branch

When `type == 2`:

1. Read `ship.currentSpeed` at ship offset `0x1A0`.
2. If current speed is greater than 1, obtain the current navigation/steering target through the native helper at `0x17FF430`.
3. Pass ship, target and default flags to the steering helper at `0x3138BFC`.
4. If that helper reports a successful condition, exit this update through the sail-state path at `0x17F0FEC`.

This is a speed-gated steering branch. The native evidence does not establish the human-readable enum name for AI type 2.

### 1.3 Duty and return-navigation branch

For other types, `IsOnDuty()` is called at `0x1806BC8`.

- If not on duty, the method updates the AI timer at `+0x38` using a frame-time delta. The absolute value is checked against a threshold loaded from a static float. If it crosses the threshold, the timer is reset and the ship is sent through a sail-state transition at `0x17F0FBC`.
- If on duty, type values 1 and 4 receive a special return-to-start check when `backToStartPoint` at `+0x74` is set. That path calls `SailBackToStartPoint` at `0x1808140`.
- The method then checks a world/player relation and evaluates the ship's distance/relative position against thresholds derived from the ship's field at `+0x124`. The constants 10 and 3 are explicitly multiplied by that ship field in the native instructions.
- Depending on the comparison, it invokes the return-to-start method, clears the boarding/fight flag at `+0x7C`, or continues to the next decision block.

**Important:** this is not a single unconditional “AI attacks nearest enemy” update. The method has distinct type, duty, speed, return and proximity branches.

### 1.4 Recovered pseudocode

```csharp
void Update()
{
    Ship ship = this.ship;
    if (ship == null)
        return;

    if (ShipStatePredicate(ship))
        return;

    if (this.type == 2)
    {
        if (ship.currentSpeed > 1.0f)
        {
            var steeringTarget = ResolveSteeringTarget();
            if (TrySteer(ship, steeringTarget))
                ship.StopOrApplySailState();
        }
        return;
    }

    if (!IsOnDuty())
    {
        this.timer += Time.deltaTime;
        if (Abs(this.timer) >= StaticDutyThreshold)
        {
            this.timer = 0;
            ship.ApplySailState();
        }
        return;
    }

    if ((this.type == 1 || this.type == 4) && this.backToStartPoint)
    {
        SailBackToStartPoint();
        return;
    }

    // Further proximity/boarding logic uses ship field +0x124,
    // constants 10 and 3, and flag +0x7C.
    EvaluateReturnAndBoardingState();
}
```

The final helper name `EvaluateReturnAndBoardingState` is explanatory pseudocode, not a recovered original method name.

---

## 2. OpenWorldGenerator.Update — recovered scheduling and generation gates

**Method RVA:** `0x17B3654`

### 2.1 Initialization and distance gate

The method initializes a set of global Unity/game classes once using a static guard byte. It then reads the world/player state and compares the current player/map position with the generator's stored position:

- generator position components are read from offsets `+0x38` and `+0x40`;
- a global world position is read from a referenced object at offsets `+0x60` and `+0x68`;
- squared planar distance is assembled using vector arithmetic;
- it is compared with a static float threshold;
- if the distance gate passes, the method invokes `Generate` (`0x17B17E4`) and `GenerateWreck` (`0x17B4350`).

The native code therefore gates some generation work on player/world displacement, rather than invoking all generators blindly every frame.

### 2.2 Timed OtherShip processing

The method reads a timer at generator offset `+0x94`, compares it with the current time, and conditionally increments it by a frame-time delta.

When the timer reaches its condition, it calls `OtherShip(0)` at `0x17B45FC`. A second random-range check is performed with a 0–100 range and compared against 39; a second check uses the same range and compares against 14, selecting `OtherShip(1)` or `OtherShip(2)` on the relevant branches.

These are native comparisons against random results, so the corresponding gates are approximately 40% and 15% of the integer range **when those branches are reached**. They are not global per-frame spawn probabilities: the timer and preceding branches constrain when they are evaluated.

### 2.3 Reef timer

The method reads a timer at `+0x80`. When the current time exceeds it, it calls `GenerateReef` at `0x17B4FE0`, then updates the timer using a delta and a static float constant. A world-state collection is checked before additional work proceeds.

### 2.4 Recovered pseudocode

```csharp
void Update()
{
    InitializeRequiredGameClassesOnce();

    if (PlanarDistanceSquared(playerWorldPosition, generatorPosition)
        >= GenerationDistanceSquared)
    {
        Generate();
        GenerateWreck();
    }

    if (OtherShipTimerCondition())
    {
        OtherShip(0);

        if (RandomInt(0, 100) <= 39)
            OtherShip(1);

        if (RandomInt(0, 100) <= 14)
            OtherShip(2);
    }

    if (ReefTimerExpired())
    {
        GenerateReef();
        AdvanceReefTimer();
    }

    // Additional world-state and timer branches continue below.
}
```

The pseudocode intentionally preserves only verified branch relationships. Exact timer units and all later branches remain unresolved.

---

## 3. Map.FillMap — location initialization and population data

**Method RVA:** `0x1905380`

### 3.1 Initialization order

The method performs one-time IL2CPP initialization of the map, location, ship and related global types. It then calls `InitLocations` at `0x190769C` before processing the location/ship data used by the map.

This establishes an important ordering constraint:

1. Initialize global map-related types.
2. Initialize the location collection.
3. Resolve the map/player context.
4. Build and populate map data.
5. Continue into the remaining fill/update paths.

### 3.2 Collection validation and iteration

The native body performs explicit null and length checks on managed arrays/lists. It reads collection counts from managed collection headers, checks indices against the count, obtains indexed elements, and validates referenced Unity objects before using their fields.

One loop compares a running index against a collection count, retrieves an element through an indexed getter, validates it, and stores a resolved reference into a managed collection. A later loop processes entries from another list and updates collection bookkeeping.

This is evidence of managed collection population and filtering, not a single flat copy.

### 3.3 Ship list path

The separate `Map.FillShipsList` method at `0x1907FD8` contains a large initialization preamble and then invokes map/ship setup helpers. It accesses multiple global collections, checks for null references, iterates an array using a bounded index and calls a per-element helper. The loop updates collection count/state after processing.

Because the target methods of several helper calls are generic IL2CPP collection/Unity routines, this report does not assign unsupported gameplay names to them.

### 3.4 Recovered pseudocode

```csharp
void FillMap()
{
    InitializeMapAndLocationTypesOnce();
    InitLocations();

    var context = ResolveMapContext();
    if (context == null)
        return;

    var source = ResolveLocationSource();
    if (source == null || source.Count == 0)
        return;

    for (int i = 0; i < source.Count; i++)
    {
        var item = source[i];
        if (!IsValid(item))
            continue;

        AddOrUpdateMapEntry(item, context);
    }

    PopulateAdditionalMapCollections();
    FillShipsList();
}
```

This is structural pseudocode: exact collection identities and all item predicates require further symbol/field resolution.

---

## 4. World AI system state transitions — consolidated findings

### ShipAI

- AI update is a multi-branch state machine, not a nearest-enemy-only loop.
- Type 2 has a dedicated speed-gated steering path.
- Duty state changes which timer and navigation paths execute.
- Types 1 and 4 can use the back-to-start flag to enter return navigation.
- Proximity logic uses ship field `+0x124` with native constants 10 and 3.
- The boarding/fight flag at `+0x7C` is explicitly written in the update path.
- Target acquisition remains a coroutine with a 2–5 second randomized rescan interval, established in the earlier stage.

### OpenWorldGenerator

- World generation is gated by player/world displacement.
- Wreck generation is paired with a distance-gated generation path.
- Other-ship processing is timer-gated and has separate random branches for indices 1 and 2.
- Reef generation is independently timer-gated.
- The method has additional branches beyond those reconstructed here; this is not a complete source-level translation.

### Map

- `FillMap` calls `InitLocations` before processing map collections.
- Managed collections are explicitly validated and iterated.
- `FillShipsList` is a separate large routine, not merely a call to `FillMap`'s location loop.

---

## 5. Evidence and remaining work

| Area | Current evidence | Remaining |
|---|---|---|
| ShipAI.Update | Type/duty/speed/return/proximity branches and field offsets | Resolve every helper target and reconstruct remaining tail branches |
| OpenWorldGenerator.Update | Distance gate, Generate/Wreck, OtherShip random gates, reef timer | Decode remaining timer/state branches and identify all static constants |
| Map.FillMap | InitLocations ordering, collection validation and iteration | Resolve collection identities and item predicates |
| Map.FillShipsList | Separate initialization and bounded collection loop | Map helper calls to managed methods and reconstruct exact filtering |
| AI enum | Observed values 1, 2, 4 in Update and 3/6 in SetBehaviour | Recover full enum names and all switch mappings |

### Completion decision

The three methods above now have evidence-backed partial control-flow reconstructions. The whole “AI and world behavior” direction is **not yet complete**: other generator methods, coroutine state machines, location selection rules, town ownership, mission scheduling and indirect call paths remain to be resolved. No claim of full C# source recovery is made.
