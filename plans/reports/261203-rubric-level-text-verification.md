# Rubric level texts and thresholds: verification

Date: 2026-12-03 · Plan: `projects/plans/quang-rubric-level-text/` · Branch: `quang/feat/maintain-v4`

## Constraint

Editing levels must not change scoring: an untouched version scores exactly as before; ACTIVE versions and answers
already scored do not change.

## Parity evidence (automated, green)

| Area | Test | Result |
|---|---|---|
| Scales and level texts, 22 task types | `LevelParametersValidatorTest`, `RubricReadServiceTest` | Defaults equal the catalog |
| Azure Pronunciation / Oral Fluency bands | `VersionThresholdsTest` | Same band for 0–100 in 0.5 steps, with and without prosody |
| Repeat Sentence Content | `VersionThresholdsTest` | Same level for 1–30 words and every in-sequence count |
| Exam and practice SCORER prompts | `LockedSectionsParityTest` | Byte-identical when locked sections are rebuilt |
| Editor serialisation | vendor-web `levelEditing.test.ts` | Untouched version sends no `levelTexts` / `levelThresholds` |

No migration; the new parameter keys are optional and omitted when empty.

## Full suites

- pte-api `./mvnw.cmd -pl app clean test`: 6077 tests, 5 failures, 1 error, 103 skipped. All six are pre-existing and
  unrelated:
  - `BillingOverviewQueriesTest` (3) and `AdminDashboardControllerTest` (1): `EXPIRING_SOON_DAYS` 7 vs tests' 30.
  - `SourceFileSizeTest`: `BrandedEmailTemplate` 306 lines, `ExamPublishService` 322 lines.
  - `ModuleStructureTest`: proctoring → session and support → itembank.
- vendor-web: `tsc --noEmit` clean; eslint 0 errors (one pre-existing warning in `_RubricTaskTypeTable`); vitest
  scoringrubric 88/88.

## Not verified

- Live AI/Azure scoring through the practice flow: the local Student account's password is unknown, so the run
  stopped at login. Live scoring is non-deterministic and would confirm the pipeline (prompt accepted, answer parsed,
  score in range), not parity.
- Prompt page still shows the stored level section; scoring already uses the answer's version.
- No browser testing by the agent (user tests the UI).
