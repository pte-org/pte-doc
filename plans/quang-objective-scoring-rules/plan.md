# Plan: answer-key scoring rules as rubric-version parameters

Status: ✅ Implemented (manual check pending) — report pte-doc/reports/261221-objective-scoring-rules-verification.md
Date: 2026-12-21
Mode: Hard (cross-repo pte-api + pte-web; stored parameter shape; exam and practice scoring paths)
Follows: [quang-scoring-rubric-transparency](../quang-scoring-rubric-transparency/plan.md) (rubric versions),
the Form-scale change of 2026-12-21 (Form levels follow the version)

## Overview

The twelve answer-key task types (multiple choice, re-order, fill in the blanks, highlight, dictation) are scored by
rules written in code (`OptionAnswerScorer`, `ReferenceAnswerScorer`). A rubric version cannot change them, so a
change of policy (for example no penalty for a wrong choice, or credit only when the whole answer is right) needs a
code change and a deploy.

Goal: the **policy** of each rule becomes a parameter of the rubric version, edited and approved like the trait
parameters. The **mechanics** stay in code: how an answer is read, what one unit is (a choice, a gap, a pair, a
word), and how text is normalised.

The Pearson Score Guide stays the default, not a constraint: an untouched version scores exactly as today.

Done before this plan (2026-12-21): the rule descriptions now state the real formula as a 0-100% item score instead
of "1 point", and the rubric screen explains that the percentage is averaged per task type and weighted by the
score template.

## Phases

| # | Phase | Repo | Status |
|---|---|---|---|
| 1 | [Rule policy model and defaults equal to today](phase-01-policy-model.md) | pte-api | ✅ |
| 2 | [Stored parameters, validation and generated descriptions](phase-02-parameters-descriptions.md) | pte-api | ✅ |
| 3 | [Scorers read the pinned version (practice, exam, retry, trace)](phase-03-scoring-paths.md) | pte-api | ✅ (step 4 deferred) |
| 4 | [Rubric editor: objective rule cards](phase-04-web-editor.md) | pte-web | ✅ |
| 5 | [Verification and docs](phase-05-verification.md) | all | 🟡 manual check pending |

Phase 2 depends on 1. Phase 3 depends on 2. Phase 4 needs the API shape fixed in phase 2 and can start then.

## Key decisions

- **Policy, not formulas.** Each rule family has a small set of options. No free-form formula or script is stored, so
  every stored value maps to tested code (same principle as `ScoringProfileRegistry`).

  | Family | Task types | Options (default first) |
  |---|---|---|
  | Single choice | MC Reading/Listening Single, Highlight Correct Summary, Select Missing Word | `rightScore` 100, `wrongScore` 0 (0-100, wrong ≤ right); a missing answer is always 0% |
  | Choices (CHOICES, WORD_CHOICES) | MC Reading/Listening Multiple; Highlight Incorrect Words | `credit` PARTIAL / ALL_OR_NOTHING; `wrongPenalty` 1 (0-5) |
  | Order | Re-order Paragraphs | `unit` ADJACENT_PAIRS / POSITIONS / ALL_OR_NOTHING |
  | Gaps | Fill in the Blanks (Drag and Drop, Dropdown, Type In) | `credit` PARTIAL / ALL_OR_NOTHING; Type In also `caseSensitive` false |
  | Dictation | Write From Dictation | `wordOrder` IN_ORDER / ANY_ORDER; `caseSensitive` false |

- **No "no floor" option.** An item score is 0-100 everywhere downstream (`AiEvaluation.markScored`, reporting
  averages), so an item never goes below 0%; the penalty only lowers a partly right answer towards 0.
- **Rule codes are family names** (`SINGLE_CHOICE`, `CHOICES`, `WORD_CHOICES`, `ORDER`, `GAPS`, `TYPED_GAPS`,
  `DICTATION`). The old codes (`PLUS_MINUS_FLOOR_ZERO`, ...) named one policy and would be wrong once it changes.
- **Storage.** One optional key `objectiveRule` per task type in the version's parameters JSON. Absent means the
  defaults, so every stored version stays valid and scores as before; no migration and no DB reset.
- **Codec size.** `RubricParametersCodec` is at 292 lines, so the new key gets its own `ObjectiveRuleJson`, like
  `ItemFormulaJson`.
- **Descriptions are generated** from the policy on the server (vi and en), so the rubric screen, the score
  explanation and the examiner view always state the rule that actually scores.
- **Which version scores an answer.**
  - Practice: the version the session pinned when it started (already pinned).
  - Exam: the version pinned on the attempt (`AttemptScoreContextView.rubricVersionPublicId`).
  - An exam without a pin uses the ACTIVE version, the same order as trait scoring (`RubricResolver.examPin`).
  - A custom task type the catalog does not know keeps the default policy.
- **Scores already stored do not change.** A new version applies to answers scored after it is pinned; rescoring
  stays an explicit action, as for trait scores.

## Risks

- The exam ingest path scores objective answers before reporting reads the attempt; it must resolve the pin without
  a second query per answer (resolve once per attempt).
- Re-order `POSITIONS` and dictation `ANY_ORDER` are new algorithms: each needs its own tests, not only the defaults.
- The editor must show what a change does: each card gets a worked example (for instance 3 right options, 2 chosen
  right and 1 wrong) recomputed from the chosen options.

## Standards

pte-api follows `docs/CODING_STANDARDS_API.md` (constants in `RubricConstants`, files under 300 lines, at most 15
classes per `internal/**` package, injected `Clock`). pte-web follows `docs/CODING_STANDARDS_WEB.md` (copy in the
feature's messages, `@pte/ui` components, files under 300 lines).
