# Verification: answer-key scoring rules as rubric-version parameters

Date: 2026-12-21
Plan: [quang-objective-scoring-rules](../plans/quang-objective-scoring-rules/plan.md)
Scope: pte-api (scoring module), pte-web (`@pte/api-client`, vendor-web scoring rubric feature)
State: implemented, automated checks done, not committed, manual check pending

## What changed

- The twelve answer-key task types name a rule family; a rubric version may set the family's policy under the
  optional task key `objectiveRule`. Absent means the Pearson default, so stored versions are unchanged and score as
  before.

  | Family | Task types | Choices (default first) |
  |---|---|---|
  | SINGLE_CHOICE | MC Reading/Listening Single, Highlight Correct Summary, Select Missing Word | rightScore 100, wrongScore 0 (0-100, wrong ≤ right; a missing answer is 0) |
  | CHOICES | MC Reading/Listening Multiple | credit PARTIAL / ALL_OR_NOTHING; wrongPenalty 1 (0-5) |
  | WORD_CHOICES | Highlight Incorrect Words | as CHOICES |
  | ORDER | Re-order Paragraphs | orderUnit ADJACENT_PAIRS / POSITIONS / ALL_OR_NOTHING |
  | GAPS | Fill in the Blanks Drag and Drop, Dropdown | credit |
  | TYPED_GAPS | Fill in the Blanks Type In | credit; caseSensitive false |
  | DICTATION | Write From Dictation | wordOrder IN_ORDER / ANY_ORDER; caseSensitive false |

- Item scores stay 0-100 and never go below 0 (`AiEvaluation.markScored` rejects anything else).
- Descriptions are generated on the server from the policy, in vi and en, as the real 0-100% formula.
- Scoring uses the pinned version's policy: practice through the session pin, exams through
  `RubricResolver.examPin` (else the ACTIVE version), read once per session in a batch.
- Rule codes are now family names; report snapshots written from now on carry them.
- Vendor-web: the rubric version editor lists the answer-key task types on the criteria tab, with an editor card per
  task type (only the family's choices, a worked example, the saved description, restore Pearson). Diffs name the
  rule setting and read an absent value as the default.

## Automated checks

| Check | Result |
|---|---|
| `.\mvnw.cmd -pl app clean test` | 6463 run, 1 failure, 0 errors, 106 skipped. The failure was `SourceFileSizeTest`: `PracticeAiScoringService.java` at 301 lines after this change. Fixed (300 lines); `SourceFileSizeTest` and `PracticeAiScoringServiceTest` rerun green. The full suite was not rerun after that one-line fix. |
| New backend tests | `ObjectiveRulePolicyScoringTest`, `ObjectiveRuleDescriberTest`, `ObjectiveRuleParametersTest`, `ObjectivePolicyResolverTest` |
| Default equals today | Existing scorer tests (`ObjectiveScoringServiceTest`, `ObjectiveRuleConsistencyTest`, ingest and practice tests) now run with `ObjectiveRulePolicy.DEFAULT` and pass unchanged |
| vendor-web `tsc --noEmit` | clean |
| vendor-web eslint (scoringrubric + its tests) | 0 errors, 1 warning that predates this change (`_RubricTaskTypeTable.tsx` exhaustive-deps) |
| vendor-web vitest `tests/unit/features/scoringrubric` | 112 passed, including `objectiveRule.test.ts` and `objectiveRuleEditor.test.ts` |
| Single-choice scores (added after the full run) | 170 affected backend tests green (objective, ingest, command, practice, catalog, read, file size); the full suite was not rerun |

## Not done / limits

- Phase 3 step 4: the policy used is not recorded on the evaluation; objective evaluations have no detail field.
  The pinned version id still identifies it.
- A custom task type that reuses a standard screen keeps the default policy (the catalog does not know its key).
- tenant-web was not type-checked; it does not use the changed types.
- Manual check on the local stack (plan phase 5) is pending.
