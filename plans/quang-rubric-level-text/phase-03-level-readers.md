# Phase 3: every reader of level texts uses the version; scoring prompts follow activation

Repo: pte-api · Depends on: phase 1 · Status: ✅

## Outcome (as built)

- `EffectiveRubric.effectiveTask()` gives the task with the version's scales and texts; the exam writing and speaking
  scorers and the practice audio scorer build their prompt, schema and score reader from it.
- `GeminiRequest.lockedSections` + `PromptTexts.active(category, key, lockedSections)`: the stored prompt is sent with
  its locked sections rebuilt from the answer's version (replaces the planned sync on activation).
- `ActiveRubricTasks` (ACTIVE version, catalog fallback) feeds the prompt pages' documents and question generation;
  the examiner screen and practice rubric read `levelsOf`.
- Tests: `LockedSectionsParityTest` (every exam and practice prompt byte-identical on an untouched version; edited
  texts are sent), scoring suite green apart from known pre-existing failures.

## Goal

Every place that shows or sends a level description reads it from the effective rubric of the version that applies,
and the stored SCORER prompts are rewritten when a version with other texts becomes ACTIVE.

## Changes

- **Readers switch from `TraitDefinition.levels()` / `TraitScale` to `EffectiveRubric.levelsOf` / `maxOf`:**

  | Reader | Version used |
  |---|---|
  | `RubricPromptBuilder` (exam AI scoring prompt, catalog fallback) | the answer's pinned version |
  | `AudioRubricPrompt`, `PracticeAudioPrompts` (practice speaking) | ACTIVE |
  | `ScoringPromptCatalogService` (prompt pages, seed) | ACTIVE |
  | `GenerationRubricTraitsService` (→ itembank review prompt) | ACTIVE |
  | `ExaminerTraitScoreResolver` (examiner screen) | the answer's pinned version |
  | `PracticeRubricService` | ACTIVE |
  | `RubricResponseMapper` (read API, phase 4) | the version read |

- **Prompt sync on activation:**
  - itembank: `PromptTexts.replaceSection(category, key, sectionId, part)` stores a new SCORER version with the
    section replaced, marked as system-made and in use, only when the text differs; the locked-section guard is
    bypassed only by this method.
  - scoring: after `RubricVersionService.activate`, for each task type whose effective level texts or scale differ
    from the previously ACTIVE version, rebuild the "levels" section with the same builder the seeder uses and call
    `replaceSection`. Same transaction: a failure rolls the activation back.
  - Practice-audio SCORER prompts (`PRACTICE_AUDIO_*`) are synced the same way.
- **AI answer bounds:** the AI response validator already checks against `EffectiveRubric.maxOf`; confirm every path
  (exam text, exam audio, practice) passes the effective rubric.

## Design constraints

- Modulith: scoring → itembank public API only; no itembank → scoring dependency.
- Prompt history shows the system version with an author note ("Cập nhật theo phiên bản rubric N").
- No reader keeps its own copy of the texts; ratchet `RubricScoreSingleSourceTest` allowlist stays empty.

## Tests

- **Parity (gate):** with default parameters, every SCORER prompt text, examiner rubric, practice rubric and
  generation rubric equals today's output (snapshot per task type).
- Activation of a version with an edited text writes one new prompt version for that task type only; activating an
  unchanged version writes none; a sync failure rolls back.
- An exam answer pinned to an older version keeps that version's texts in its prompt and examiner screen.

## Quality / testing state

- [x] Readers switched
- [x] Locked sections follow the answer's version (replaces sync on activation)
- [x] Parity tests green, Modulith test shows no new violation
