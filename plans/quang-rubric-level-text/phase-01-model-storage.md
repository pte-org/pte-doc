# Phase 1: model, storage and validation of levels and thresholds

Repo: pte-api · Depends on: — · Status: ✅

## Goal

A rubric version can carry, per task type, its own level texts, level counts and thresholds. `EffectiveRubric`
answers every question about a trait's levels from the version first and the catalog second. Nothing that scores
uses the new values yet (phases 2 and 3).

## Changes

- **`RubricParameters`** gains `levelTexts` (`Map<String, List<String>>`, index = level) and `levelThresholds`
  (`Map<String, List<Integer>>`, index 0 = level 1). Both default to empty; existing constructors keep working.
- **`RubricParametersCodec`:**
  - `levelTexts` and `levelThresholds` are optional task keys (old rows decode); strict shape otherwise (arrays of
    non-blank strings, arrays of JSON integers, known trait keys only).
  - Encode writes them only when non-empty, so an untouched version is byte-identical.
- **`RubricParametersValidator`** (all codes in `RubricConstants`, messages unchanged elsewhere):
  - `traitScales` may differ from the catalog only for editable traits (AI_LLM, AZURE, Repeat Sentence Content).
  - Level texts: a list of 2–11 non-blank texts, each ≤ a set length; its size must equal the trait's scale + 1.
  - Thresholds: only for AZURE traits and Repeat Sentence Content; size = scale; integers 0–100; Azure strictly
    ascending, Repeat Sentence ascending with level 1 allowed at 0.
  - Per-word, Answer Short Question and Form keep their catalog scale; their texts may change, not their count.
  - Gate traits keep level 0.
- **`EffectiveRubric`:**
  - `levelsOf(trait)`: the version's texts, else the catalog's.
  - `maxOf(trait, wordCount)`: Form and per-word unchanged; any other trait's maximum is the version's scale.
  - `thresholdsOf(trait)`: the version's thresholds, else empty (callers fall back to their defaults in phase 2).
- **`RubricConstants`**: new codes (`RUBRIC_LEVEL_TEXTS_INVALID`, `RUBRIC_LEVEL_THRESHOLDS_INVALID`,
  `RUBRIC_SCALE_NOT_EDITABLE`), keys `PARAM_LEVEL_TEXTS`, `PARAM_LEVEL_THRESHOLDS`, limits.

## Design constraints

- `EffectiveRubric` and `RubricParameters` stay in the public `com.pte.scoring.rubric` package; no new module edge.
- No file over 300 lines (`EffectiveRubric` is 118, the validator 144: move the new rules to a
  `LevelParametersValidator` helper if needed); `internal/**` ≤ 15 classes per package.
- Existing error codes and messages are preserved.

## Tests

- Codec: an old JSON without the keys decodes to empty maps and re-encodes byte for byte (fixture = seed JSON of
  every task type); a JSON with the keys round-trips.
- Validator: each rule above, accepted and rejected, with its code.
- `EffectiveRubric`: `levelsOf` / `maxOf` with and without overrides; per-word and Form unchanged.
- **Parity:** for every catalog task type, the default parameters give the same `maxOf` and level texts as the catalog.

## Quality / testing state

- [x] Model and codec
- [x] Validator rules
- [x] EffectiveRubric accessors
- [x] Tests green, ratchet tests unchanged
