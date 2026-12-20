# Stage 33 — metadata call-target ambiguity and resolver validation

## Scope

This stage hardens the direct ARM64 `BL` call resolver. It does not add new reverse-engineered game behavior: it makes the existing call-graph evidence safer to interpret when multiple IL2CPP metadata records share a native address.

## Address indexing

The resolver now maps each nonzero native address to a list of distinct method names rather than a single name. This prevents Python dictionary construction from silently discarding aliases.

For each direct `BL` target, the resolver emits one of four classifications:

| Classification | Meaning |
|---|---|
| `selected_batch_method` | The target address is a method section present in the supplied disassembly batch. |
| `metadata_method` | Exactly one metadata method record/name resolves to the target address, and it is outside the selected batch. |
| `ambiguous_metadata_address` | More than one distinct metadata method name resolves to the target address. |
| `non_metadata_target` | No ScriptMethod entry resolves to the target address. |

Ambiguous rows preserve all candidate names in `target_method_candidates` as a JSON array. The singular `target_method` column is deliberately empty for ambiguous addresses; choosing one alias would overstate the evidence.

## Summary fields

The JSON summary includes:
- number of metadata records and unique nonzero addresses;
- number of addresses with multiple distinct method names and total records at those addresses;
- direct BL count and unique target count;
- counts by target classification;
- unique metadata targets, metadata targets outside the batch, ambiguous targets and non-metadata targets;
- top 50 uniquely resolved metadata methods by call count.

The counts describe direct `BL` instructions only. They do not represent virtual/interface dispatch, indirect `BLR` calls, unresolved function-pointer calls, or semantic call relationships inferred from data flow.

## Validation

The regression suite covers:
1. preservation of multiple method names at one address without duplicate names;
2. explicit ambiguous-target classification and candidate preservation;
3. unique metadata resolution and selected-batch classification.

The ARM64 instruction parser is anchored to disassembly instruction lines and recognizes the standard LLVM-style `address: encoding bl 0xTARGET` format. Other disassembler syntaxes must be normalized or explicitly supported before their output is used.

## Evidence boundary

This stage validates the resolver with synthetic fixtures. It does not claim a new run over the original `script.json` and `libil2cpp.so`; those inputs are not part of the CI checkout. The earlier Stage 29 numeric call-graph results remain unchanged until the resolver is rerun against the original files.
