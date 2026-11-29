# Verification: Section-level timing for Reading and Listening

Date: 2026-11-29 · Plan: `projects/plans/quang-template-section-timing/plan.md` · Branch: `quang/feat/maintain-v3` (pte-api,
pte-web), not committed.

## What changed

- **pte-api:**
  - Migration **V66**:
    - `exam_definitions.reading_seconds` / `listening_seconds` (≥ 60, nullable);
    - `exam_attempts.reading_budget_seconds` / `listening_budget_seconds`;
    - backfill as described in the migration header.
  - Templates take the two part times through the existing save request (`PUT .../items`, admin and host); a value left
    out keeps the current one.
  - Host drafts and admin clones copy them. Activation refuses a part that has questions but no time. There is no upper
    bound.
  - Feasibility: Reading/Listening with a part time report it as `budgetSeconds` (min = max), with no window and no
    "cannot fit". The window check stays for Speaking & Writing (activation and host standard label).
  - Runtime:
    - The attempt copies the part times at start.
    - `TimerService` runs READING and LISTENING (SST included) on one clock per part.
    - `examEndTime` = Speaking/Writing items + both part times.
    - An exam without part times falls back to the old per-item sum.
- **pte-web:**
  - api-client types.
  - vendor-web admin editor: "Part times" panel; Reading/Listening rows show "Part time" instead of prep/response
    inputs; unsaved-change tracking includes the part times.
  - tenant-web host editor: same panel and rows.
  - `@pte/ui` `DurationSummary`: shows one figure when min = max.
  - EN/VI copy.

## Deviation from the plan

- **Storage:** the part times live as columns on `exam_definitions`, not inside `ExamTimeFrame`. That embeddable is
  all-or-nothing and its response uses `int`, so a template without a time frame could not hold a part time.
- **Pinning:** budgets are pinned on the **attempt** at start, not in the exam snapshot. The snapshot already pins the
  template id and version, and ACTIVE templates are immutable.
- **Endpoints:** no new endpoint. The save request carries the fields.
- **Migration fallback:** a part summing to under a minute with no window takes Pearson's maximum (30 min Reading, 39 min
  Listening). Using 60 s made an exam unusable.

## Checks run

| Check | Result |
|---|---|
| `mvnw -pl app clean compile`, `test-compile` | OK |
| New tests: `TimerServicePartBudgetTest` (7), `PartTimeRulesTest` (4), plus `TimerServiceTest` (10) | 21/21 pass |
| attempt + assessment test packages (550 tests) | pass after fixture updates (part times added to activatable fixtures, `FakeExam` stubs `partTimes`) |
| Full `app` suite | 6076 run, 5 failures + 1 error, all pre-existing |
| tsc tenant-web, vendor-web, ui, api-client | clean |
| vitest tenant-web 1203, vendor-web 1010, ui 426, api-client 938 | all pass (new: `partTimes.test.ts` ×2) |
| eslint `features/scoretemplate`, `features/hostTemplates` | clean |
| Local DB | V66 applied by hand; app container rebuilt and healthy, no schema-validation error |

Pre-existing failures in the full suite:
- `SourceFileSizeTest`: `BrandedEmailTemplate` 306 lines, `ExamPublishService` 322 lines.
- `ModuleStructureTest`: the known proctoring and support violations.
- `expiringSoonDays` 7 vs 30: `BillingOverviewQueriesTest` ×3, `AdminDashboardControllerTest` ×1.

## Not checked

- No end-to-end attempt against the API: it needs a signed-in student and session.
- No UI check by the agent (the user checks the UI).
- pte-app was read, not run.
  - It seeds each task's countdown from the server's `responseSeconds`, which is the live remaining part time, as it
    already is for Reading.
  - SST now shows the remaining Listening time instead of its own 10 minutes, as decided.
- `ScoreTemplateEditorView.tsx` was already over 300 lines (441). It is now 451; the two duplicated save payloads were
  folded into one helper.
- The quality gate was skipped at the user's request.
