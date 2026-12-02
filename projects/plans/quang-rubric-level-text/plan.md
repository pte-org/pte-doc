# Plan: editable levels, level texts and thresholds per rubric version

Status: 🚧 In progress (phases 1–3 done)
Date: 2026-12-02
Mode: Hard (pte-api scoring + itembank prompt sync + pte-web editor; touches how exams are scored)
Follows: [quang-scoring-rubric-transparency](../quang-scoring-rubric-transparency/plan.md) (rubric versions, V32)

## Overview

A rubric version today stores only numbers: trait weights, Form bands and gates. The scale of every trait, the text
of every level and the thresholds of the traits that code computes are fixed in the Java catalog. The supervisor and
the admin want to:

- set **how many levels** a trait has (its scale 0–N);
- **edit the text** of each level, and fill in a new level that Pearson does not describe;
- edit the **thresholds** of the computed traits: the Azure table of Pronunciation and Oral Fluency, and the
  "share of words in sequence" bands of Repeat Sentence Content;
- edit all of this on a screen laid out like the task-type detail screen (Overview / Criteria tabs, trait cards,
  level list) instead of the current list of number fields.

## Hard constraint: scoring must not change by itself

- A version created today carries **exactly** the current values: Pearson texts, catalog scales, Azure 30/45/60/75/90,
  Repeat Sentence 0 / 50% / 100%.
- Old stored versions have none of the new keys and decode to the same values; the ACTIVE version is not rewritten.
- Answers already scored keep their stored scores. Rescoring only happens through the existing explicit flows.
- **Parity tests** gate every scoring phase: with default parameters the new code gives the same trait scores, item
  scores, prompts and stored JSON as the current code, for every task type.

## Phases

| # | Phase | Repo | Status |
|---|---|---|---|
| 1 | [Model, storage and validation of levels and thresholds](phase-01-model-storage.md) | pte-api | ✅ |
| 2 | [Computed traits read their thresholds from the version](phase-02-computed-thresholds.md) | pte-api | ✅ |
| 3 | [Every reader of level texts uses the version; scoring prompts follow activation](phase-03-level-readers.md) | pte-api | ✅ |
| 4 | [Read API and api-client types](phase-04-api-contract.md) | pte-api, pte-web | ✅ |
| 5 | [Version editor laid out like the detail screen](phase-05-editor-ui.md) | pte-web | ⬜ |
| 6 | [Simulator, verification and report](phase-06-verification.md) | all | ⬜ |

Phase 2 and 3 depend on 1 and are independent of each other. Phase 4 depends on 1 (the read API also needs 3's
effective levels). Phase 5 needs the contract of phase 4. Phase 6 closes.

## Key decisions

- **Storage: two optional keys per task type** in `scoring_rubric_versions.parameters`, no migration.
  - `levelTexts: {trait: [text of level 0, …, text of level N]}`: the full list for a trait whose text or count
    differs from the catalog.
  - `levelThresholds: {trait: [threshold of level 1, …, level N]}`: for a computed trait whose thresholds differ.
  - A key is written only when it has content, so an untouched version encodes byte for byte as today.
  - `traitScales` may now differ from the catalog for the traits whose count is editable.
- **What may change, by scoring source:**

  | Trait | Level count | Level text | Thresholds |
  |---|---|---|---|
  | AI-scored (`AI_LLM`) | editable (2–11 levels) | editable | none |
  | Pronunciation, Oral Fluency (`AZURE`) | editable = thresholds + 1 | editable | min Azure score per level, 0–100, strictly ascending |
  | Repeat Sentence Content | editable = thresholds + 1 | editable | min % of words in sequence per level, ascending, 0–100; level 1 at 0 means "at least one word" |
  | Form | follows the Form bands (unchanged rule) | editable | the Form bands editor |
  | Read Aloud Content (per word), Answer Short Question (0/1) | fixed | editable | none |

- **`EffectiveRubric` is the single source** of a trait's levels, maximum and thresholds; nothing else reads
  `TraitDefinition.levels()` or `TraitScale` for scoring.
- **Scoring prompts follow the answer's version (changed during phase 3).** Instead of rewriting stored prompts on
  activation, the locked "levels" (and "guard") sections are rebuilt at call time from the answer's pinned rubric
  version through `PromptTexts.active(category, key, lockedSections)` (itembank public API; scoring already depends
  on itembank). The other sections stay the stored, admin-edited ones. An answer pinned to an older version is
  therefore always scored with that version's texts, and an untouched version sends the stored text byte for byte
  (`LockedSectionsParityTest`). No prompt version is written by activation. The prompt page shows the ACTIVE
  version's levels from the rubric API (phase 5), display only.
- **Pearson stays visible.** The read API returns the Pearson text next to the effective one, so the editor can mark
  "Đã sửa so với Pearson" and offer "Khôi phục nguyên văn".
- **Azure calibration label stays "uncalibrated"** whether or not thresholds are edited.

## Out of scope

- Editing the formula of Read Aloud Content (per word) or Answer Short Question (right/wrong).
- Translating level texts; they stay one text per level (Pearson's are English).
- Changing scores already stored; only the existing rescore flows may do that.
- A new Azure mapping table version; overrides live in the rubric version.

## Risks

- **Silent scoring drift.** Mitigation: parity tests in phases 1–3 compare old and new on default parameters across
  every task type, and the encode test proves untouched versions round-trip byte for byte.
- **AI answers outside a new scale.** The AI response validator already reads `EffectiveRubric.maxOf`; phase 3 adds
  a test with a raised and a lowered scale.
- **Prompt and rubric out of step.** The sync runs in the activation transaction; a failure rolls back the
  activation instead of leaving the old text in the prompt.
- **Examiner and practice screens** show the version's texts; a version pinned by an older exam keeps its own texts.
- **Local `local-schema` database** may hold old versions: they decode unchanged because the keys are optional.
