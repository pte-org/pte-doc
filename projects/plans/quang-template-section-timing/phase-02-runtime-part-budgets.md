# Phase 2: Runtime: part budgets drive the exam clock

Repo: pte-api · Depends on: phase 1

## Goal

During an attempt, Reading and Listening each count down from the pinned part budget, with all their items sharing one
clock. The whole-test end time equals the per-item Speaking/Writing sum plus the two budgets.

## Steps

1. **Pin the budgets:**
   - Find where item `prepSeconds`/`responseSeconds` are fixed into the generated exam (`ExamGenerationService` →
     exam version / snapshot → `contentService.loadForStart` → `ExamItemView`).
   - Carry `readingSeconds` and `listeningSeconds` the same way, at exam level.
   - Null for exams generated before this change.
2. **One source of truth:**
   - Add a small `PartBudgets` value (attempt module, internal) built from the pinned exam.
   - `budgetFor(section, items)` returns the pinned value, or Σ(prep + response) of that section's items when the value
     is null (old exams).
3. **`TimerService`:**
   - `SECTION_SCOPED_SECTIONS` = READING and LISTENING.
   - `sectionBudgetSeconds` delegates to `PartBudgets`.
   - Listening behaves exactly like Reading today: the clock starts at the first item of the part and the effective prep
     is 0.
   - Update the class Javadoc, which still says LISTENING is per task.
4. **`AttemptStartFlow` line 136–140:** `totalExamSeconds` = Σ(prep + response) of SPEAKING/WRITING items +
   `budgetFor(READING)` + `budgetFor(LISTENING)`. Use the same `PartBudgets` instance as `TimerService`.
5. **Audio replay and auto-advance:**
   - Check that `AttemptAudioPlayback` and `AttemptTaskProgression` do not assume a per-item Listening deadline.
   - Fix only what breaks.

## Design Constraints

- Inject `Clock`; no `Instant.now()`.
- Old exams (null budgets) behave exactly as before. Cover this with a test.
- Keep TimerService free of persistence beyond the attempt fields it already owns. No new attempt columns are needed:
  no SST carve-out, so no pause bookkeeping.

## Quality/Testing State

- `TimerServiceTest`:
  - Reading uses the pinned budget;
  - Listening is section-scoped and SST shares the budget;
  - remaining time = budget − elapsed and never goes below 0;
  - a null budget falls back to the row sum.
- `AttemptStartFlow` test: `examEndTime` = S&W sum + both budgets.
- Regression: the existing attempt/timer tests pass.
- `ck:quality --gate` before marking done.
