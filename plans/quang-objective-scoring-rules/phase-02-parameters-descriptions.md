# Phase 2: stored parameters, validation and generated descriptions

Repo: pte-api · Status: ✅

## Goal

A rubric version can store a policy per answer-key task type; the server validates it, returns it, and describes
it in words.

## Steps

1. `RubricParameters` gains `objectiveRule` (nullable `ObjectiveRulePolicy`; null = the catalog default).
2. New `ObjectiveRuleJson` (decode/encode) for the optional task key `objectiveRule`; register the key in
   `RubricParametersCodec.OPTIONAL_TASK_KEYS`. Decoding stays strict: unknown fields, a field outside the task's
   family, or a wrong type are `RUBRIC_PARAMETERS_MALFORMED`.
3. `RubricParametersValidator`: the key only on answer-key task types; `wrongPenalty` 0-5; enum values known.
   New error code `RUBRIC_OBJECTIVE_RULE_INVALID` in `RubricConstants`.
4. `EffectiveRubric.objectiveRule()` returns the version's policy or the catalog default.
5. `ObjectiveRuleDescriber` builds the vi and en description from the policy, with every phrase in
   `RubricConstants` (the strings added on 2026-12-21 become the default-policy output).
6. Read API: `ObjectiveRuleResponse` gains the policy fields, `descriptionEn`, and the family's allowed options, so
   the editor does not hard-code which options a task type has. `descriptionVi` keeps its meaning.
7. Diff and activation impact (`RubricDiffService`, impact paths) list `taskTypes.X.objectiveRule.*` changes.

## Tests

- Codec round trip with and without the key; stored versions without it decode unchanged.
- Validator rejects each invalid case with the right code.
- Describer output for the default of every family equals the current constants; one output per option.

## Done when

`PUT /scoring-rubrics/versions/{id}` accepts and returns an objective policy, the diff shows it, and the read API
describes it from the stored values.
