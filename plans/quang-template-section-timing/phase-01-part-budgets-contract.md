# Phase 1: Template part budgets: data and admin contract

Repo: pte-api · Depends on: none

## Goal

A template stores one time for its Reading part and one for its Listening part. The admin (official template) and the
host (own draft) can read and update them. The window "cannot fit" checks no longer apply to those two parts.

## Steps

1. **Migration V66** (re-check the latest number first):
   - Add `reading_seconds INTEGER NULL` and `listening_seconds INTEGER NULL` to `exam_definitions`.
   - Add `CHECK (> 0)` when not null.
   - Backfill each template:
     - Each part gets Σ(prep_seconds + response_seconds) of its items.
     - If that sum is 0 and a frame max exists, use `reading_max_seconds` / `listening_max_seconds`.
     - Templates without items in a part stay NULL.
2. **`ExamTimeFrame`:** add `readingSeconds` and `listeningSeconds` components. Update every constructor call; a
   positional record breaks them, so grep `new ExamTimeFrame(`.
3. **Contract:**
   - `UpdateExamTimeFrameRequest` gains the two fields.
   - `ExamTimeFrameResponse` and `ExamDefinitionResponse` expose them.
   - `ExamTimeFrameRules.fromRequest` validates:
     - minimum 60 s;
     - required (> 0) when the template has items in that part (checked on activation, not on every draft save).
   - Codes and messages go in the assessment `*Constants` file.
4. **Feasibility:**
   - `PartTimeReport` / `PartTimeFeasibilityResponse` report the entered budget for Reading and Listening.
   - Add `budgetSeconds` additively; keep the old fields so the web apps do not break before phase 3.
   - Reading and Listening are always "fits" when a budget is set.
5. **Checks:**
   - `ExamTimeFrameActivationCheck` and `HostTemplateStandardCheck` skip the window comparison for READING and LISTENING.
   - They require the part budget instead.
   - Speaking & Writing keep the window check.
6. **Host copy:** confirm `ExamDefinitionCommandService` line 92 carries the new fields, and add a test for it.

## Design Constraints

- Messages and error codes go in `*Constants`; keep the existing error envelope (`COMMON_EXCEPTION_SETUP.md`).
- No file over 300 lines; `internal/**` packages stay ≤ 15 classes. Split `ExamTimeFrameRules` if needed.
- Cross-module reads go through the public `ExamDefinitionService` API.
- Do not drop the old min/max columns.

## Quality/Testing State

- Unit tests:
  - `ExamTimeFrameRules`: the 60 s minimum, no ceiling check, and the required-when-items rule;
  - the activation check: R/L skip the window, a missing budget is refused;
  - the host copy carries the budgets;
  - the feasibility response includes `budgetSeconds`.
- `ApiInventoryExportTest` is unchanged (no new endpoint), or its count is updated if the contract export changes.
- Compile with `clean` (stale classes from the VS Code Java server).
- `ck:quality --gate` before marking done.
