# Phase 2: computed traits read their thresholds from the version

Repo: pte-api · Depends on: phase 1 · Status: ✅

## Goal

Pronunciation, Oral Fluency and Repeat Sentence Content are banded with the version's thresholds when it has them,
and exactly as today when it does not.

## Changes

- **Azure (one entry point):** `SpeechBands.mappingOf(rubric)` builds the `AzureBandMapping` from the version's
  `levelThresholds` for `PRONUNCIATION` and `ORAL_FLUENCY` when present, else from the catalog table it names. The
  stored score detail keeps the table version and gains `"overridden": true` when thresholds came from the version.
  Callers (`ReadAloudScorer`, `RepeatSentenceScorer`, `GeminiSpeakingScorer`) need no change.
- **Repeat Sentence Content:** `RepeatSentenceContent.measure(sentence, heard, thresholds)`.
  - Rule: level 0 when no word is in sequence; otherwise the highest level whose threshold `t` satisfies
    `inSequence × 100 ≥ t × total` (whole numbers, nothing rounded).
  - Defaults `[0, 50, 100]` reproduce today's 1 / 2 / 3 exactly.
  - Both call sites (`RepeatSentenceScorer`, `CountedTraits`) pass `rubric.thresholdsOf(CONTENT)` or the default.
- **Bounds:** a band above the trait's scale can no longer occur because the validator ties the scale to the
  thresholds; a defensive check fails closed with the existing scoring error.

## Design constraints

- No second copy of the default thresholds: `RepeatSentenceContent` and `AzureBandMappingCatalog` stay their owners.
- Practice speaking and exam speaking share the same entry points; no duplicate rule.

## Tests

- **Parity (gate):**
  - Azure: for Azure scores 0–100 in steps of 0.5 (and null/missing prosody), default parameters give the same
    Pronunciation and Oral Fluency bands as `AzureBandMappingCatalog` v1.
  - Repeat Sentence: for sentences of 1–30 words and every in-sequence count, default thresholds give the same level
    as the current `bandOf`.
  - Existing `ScorerSimulatorParityTest` and `ScorerSimulatorPipelineParityTest` stay green.
- Overrides: a version with a 6th Azure level at 95 reaches level 6; a Repeat Sentence table `[0, 40, 80, 100]` gives
  four levels.

## Quality / testing state

- [x] Azure thresholds from the version
- [x] Repeat Sentence thresholds from the version
- [x] Parity tests green
