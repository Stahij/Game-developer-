# Quest content pipeline, project model and completion-event routing (stage 24)

## Scope and evidence

This stage examines the side-quest content pipeline as a whole: XML project loading, hierarchical quest records, typed property access, availability and replay state, reward/custom-action processing, and world-event completion checks. It also inventories the mission-facing data schema.

Primary evidence:
- `/mnt/data/dumper_original/dump.cs` (IL2CPP metadata);
- `/mnt/data/original_work/native/libil2cpp.so` (ARM64 native disassembly);
- method bodies inspected for `Project.Load`, `Project.LoadText`, `ProjectItem.LoadXml`, `SideQuestsManager.InitFromFiles`, `GetEnabledQuests`, and the completion-check family.

The report does not claim original C# source recovery. Native helper calls whose semantics are not exposed by metadata remain unnamed.

## 1. Content model: Project → ProjectItem → ItemProperty

### Project

`HNGquest.Project` (TypeDefIndex 7970) contains one root `ProjectItem`. Its API:
- `Load(string projectPath)`;
- `LoadText(string text)`;
- `FindItemByUID(int uid)`;
- template XML header/footer and enum-template helpers.

The project is therefore a parsed hierarchical content document, not a flat quest array.

### ProjectItem

Each `ProjectItem` stores:
- parent reference;
- string `id`;
- integer `uid`;
- string `name`;
- list of `ItemProperty`;
- child `ProjectItem` list;
- cached giver, target and next-giver town names.

Its API supports XML loading, property existence/value tests, property lookup, child lookup by UID, and typed scalar/array accessors for bool, int, float, string and enum values.

This structure supports a tree of quest lines and quest entries, with typed fields attached to each node. Parent/child relationships and UIDs are explicit in metadata.

### ItemProperty

`ItemProperty` stores an identifier and an object-backed value, and exposes typed conversions:
- `StringValue()`;
- generic `EnumValue<TEnum>()`.

The ProjectItem typed getters route through these property objects. This is a generic property schema rather than a fixed C# field per XML property.

## 2. XML loading pipeline

### Project.Load

Native method RVA `0x172A148`:
- initializes runtime metadata/type references on first use;
- resolves the supplied path through a file/path helper;
- performs a runtime type/interface compatibility check on the resolved object;
- invokes a shared loading helper;
- if the load path does not produce a successful result, it falls back to a text/stream retrieval helper and calls `LoadText`;
- returns a boolean derived from the shared load result.

The native body proves that loading is delegated through runtime/file helpers and that the method has a fallback path into `LoadText`. It does not expose the exact file encoding or XML parser implementation in a directly nameable form.

### Project.LoadText

Native method RVA `0x172A234`:
- initializes several XML/runtime metadata references;
- obtains a new root `ProjectItem`;
- calls its constructor;
- stores it as the Project root;
- invokes a shared XML parsing/loading helper with the root and input text;
- returns the helper's success/failure result.

This confirms that text loading constructs a fresh root node and delegates document parsing to the ProjectItem/XML path.

### ProjectItem.LoadXml

Metadata RVA `0x172903C`. The method accepts an `XmlNode` and belongs to the recursive node loader. Combined with parent/child fields and typed property lists, this is the XML-to-tree boundary. The exact node-name/attribute handling should be reconstructed from its full native body before claiming the precise XML grammar.

### SideQuestsManager.InitFromFiles

Metadata RVA `0x184C254`. The method is a short wrapper that obtains project/content input through a helper, initializes the manager's project state, and stores the resulting project reference. The exact path/resource name is not encoded as a readable string in the native body inspected here. It is therefore not safe to claim a particular filename or directory from this method alone.

## 3. Quest schema: prerequisites, mission parameters and rewards

The SideQuestsManager XML field identifiers describe a broad schema.

### Availability and prerequisites
- mission type;
- required task;
- required quest;
- delay days;
- giver character and giver town;
- other-town recall;
- quest-line and UID tracking;
- replay limits and replay counters.

### Mission objectives and target data
- target town;
- cargo type and amount;
- target ship, party, AI behavior and count;
- escorted ship/party/name;
- rescue ship/party/name;
- treasure difficulty.

### Dialog and branching
- start, refused, briefing, intermediate, finished and failed dialog identifiers;
- custom choices/actions;
- descriptions and parameterized text.

### Rewards and post-completion actions
- gold;
- ship;
- blueprint;
- skill;
- ruby;
- treasure map;
- extra base;
- crew fill;
- set-player-base;
- custom action execution.

This schema supports data-driven quests with multiple objective categories, prerequisites, dialogue states, branch choices, rewards and post-completion side effects. The field inventory does not prove that every quest uses every field.

## 4. Availability, progression and replay state

### Manager state

`SideQuestsManager` stores:
- loaded `Project`;
- `enabledQuests` and `enabledQuestsInMission`;
- active quest and quest-window state;
- solved quest dictionary;
- replay-count dictionary;
- replay limits and last-quest UIDs;
- Portugal-related locks and a base-siege disable flag.

### API behavior established by method grouping

- `GetEnabledQuests()` returns a list of `ProjectItem` nodes, rather than a list of strings.
- `GetNextQuest(ProjectItem afterQuest)` advances through the project hierarchy.
- `SetSolvedQuest` has overloads accepting a ProjectItem or explicit quest-line UID, quest UID and day.
- `IsSolvedQuest` has UID and ProjectItem overloads.
- `IncreaseReplayedQuestsCount`, `GetReplayedQuestsCount` and `CanReplaySideQuests` maintain replay policy.
- `GetSaveString` / `LoadFromString` persist manager state.

The manager therefore separates content definition (Project tree) from runtime availability/completion state (enabled lists, solved dictionary, replay counts and active quest).

### Important unresolved detail

The exact prerequisite evaluation order and each field's default/fallback semantics are not yet established. In particular, the presence of `requiredQuest`, `requiredTask` and `delayDays` does not by itself prove whether prerequisites are conjunctive, disjunctive, or overridden by custom actions.

## 5. Completion checks are event-category specific

The manager exposes separate methods:

| Completion check | RVA | Event domain indicated by method |
|---|---:|---|
| `CheckFinished_SailToTown` | `0x1853520` | Arrival/sailing to a town |
| `CheckFinished_TransportCargoToTown` | `0x1853648` | Cargo delivery to a town |
| `CheckFinished_EscortShip` | `0x1853850` | Escort target ship |
| `CheckFinished_AttackTown` | `0x1853978` | Town attack |
| `CheckFinishedOnMission_WrongArea` | `0x1853AC4` | Mission area mismatch/failure condition |
| `CheckFinished_FindTreasure` | `0x1853BA4` | Treasure discovery |

This method family demonstrates that quest completion is evaluated across multiple world and mission event categories. It is not one generic “mission ended” callback.

### Active quest job bridge

Additional static methods:
- `ActiveQuestJob_QuestType()`;
- `ActiveQuestJob_Check()`;
- `ActiveQuestJob_GetRandomSeedFromQuest()`;
- `ActiveQuestJob_Clear()`.

These methods form an adapter between the active quest record and the general Job system. They expose quest type/check/seed/clear operations to job-facing code. The exact callers and the meaning of the random seed still require call-graph tracing.

## 6. Reward and custom-action pipeline

The manager exposes:
- `GetQuestRewardText(ProjectItem,bool)`;
- `AddQuestRewards(ProjectItem)`;
- `ExecuteFinishedCustomActions(ProjectItem)`;
- `SolveActiveQuest()`;
- `FailActiveQuest(...)`;
- `SolveQuestMessageCallback(int)`.

This separates reward display from reward application and custom post-completion actions. Failure handling accepts flags for mission restart and failed-dialog display, and can accept a failed-dialog identifier. Therefore failure is a managed state transition with configurable presentation/restart behavior, not merely deletion of the active quest.

The exact order of solved-state persistence, reward application and custom actions must be established from full method bodies and call sites before being treated as an atomic transaction.

## 7. Integrated event flow

Evidence-backed architecture:

1. A project path or text is loaded into a `Project`.
2. XML content is represented as a tree of `ProjectItem` nodes, each with typed `ItemProperty` entries.
3. `SideQuestsManager` holds the content tree separately from runtime enabled/solved/replay state.
4. Quest selection uses ProjectItem records and manager progression APIs.
5. Active quest fields describe target towns, cargo, ships, parties, mission types and dialogue branches.
6. Separate completion checks evaluate travel, cargo delivery, escort, attack, area and treasure event categories.
7. Solving/failing a quest enters reward/custom-action or failure/restart handling.
8. Active quest adapter methods expose selected quest properties to the general Job layer.

This establishes a content-driven quest pipeline and a multi-event completion architecture. It does not yet prove which gameplay event producers invoke each completion method.

## 8. Next broad investigation pass

Continue across connected event producers and consumers:

- trace callers of all six completion checks;
- map `eQuestMissionType` values to mission/job types and mission subclasses;
- reconstruct `GetEnabledQuests` prerequisite evaluation and `GetNextQuest` traversal;
- inspect `AddQuestRewards` and `ExecuteFinishedCustomActions` to identify actual game-state mutations;
- trace `ActiveQuestJob_*` into `Job.Check/Generate/ActivateSideQuest`;
- map Project XML field IDs to actual string constants and bundled XML/content assets if present in the supplied package;
- identify persistence format for solved quests/replay counts and its migration/default behavior.

## Limitations

- XML field names and method signatures establish the content schema but not every runtime rule.
- The native loader delegates to opaque parser/file helpers; exact XML grammar and file path are not claimed.
- Completion method names identify event categories, not their full predicates.
- Reward/action ordering and transaction semantics remain unresolved.
- IL2CPP metadata does not retain original C# comments or local variable names.
