# Phase 5: version editor laid out like the detail screen

Repo: pte-web (vendor-web `features/scoringrubric`) · Depends on: phase 4 · Status: 🟡

## Goal

Editing a version looks like reading a task type: the same two tabs, the same trait cards, the same level list, with
the numbers and texts editable in place.

## Changes

- **Overview tab:** the formula strip (trait, scale, weight) and gate banner of the detail screen, updating live.
- **Criteria tab:** one card per trait, as on the detail screen, with:
  - **Số mức chấm (thang 0–N)**: typing 5 shows levels 0–5 with their texts; 6 adds an empty level 6 to fill;
    lowering hides the extra levels (their text is kept until save so raising again restores it). Locked with a
    one-line reason for per-word, Answer Short Question and Form.
  - **Trọng số** labelled "mức nặng trong điểm câu", the existing typed input.
  - Gate switch.
- **Levels of the picked card:** each level a text box, "Đã sửa so với Pearson" when it differs, "Khôi phục nguyên
  văn" per level and per trait; a new level is empty and required before save.
- **Thresholds:** for Azure traits "Điểm Azure ≥" per level; for Repeat Sentence Content "% từ đúng thứ tự ≥" per
  level; validated ascending and 0–100 with the same rules as the server; the uncalibrated notice stays.
- **Form bands:** the existing editor moves into the Form card.
- Task-type picker, save, submit, diff and impact panels keep their place.
- The old `_TraitWeightEditor` list is removed once the cards replace it.

## Design constraints

- Reuse the detail components (`_TraitCards`, `_LevelList`, `_RubricOverviewTab`) with an edit mode rather than a
  second set of look-alikes; shared visuals only through `@pte/ui`.
- Copy in `messages/*.ts` / `versionConstants.ts`, vi and en; no hardcoded strings.
- Components ≤ 150 lines, files ≤ 300.
- No browser testing by the agent; verification is tsc, eslint and vitest.

## Tests

- Serialising the draft: only traits that differ from Pearson send `levelTexts` / `levelThresholds`; an untouched
  version sends exactly today's parameters.
- Level count: raising adds an empty level, lowering hides levels, locked traits ignore input.
- Threshold validation mirrors the server's rules.
- Render tests for the two tabs in edit mode.

## Quality / testing state

- [ ] Overview tab
- [ ] Criteria cards with count, weight, gate
- [ ] Level text editing and Pearson restore
- [ ] Threshold editors
- [ ] tsc, eslint, vitest green
