# Phase 3: Template editors and duration summary

Repo: pte-web · Depends on: phase 1 response shape

## Goal

The admin template editor (vendor-web) and the host draft editor (tenant-web) take one time for Reading and one for
Listening. Rows of those parts no longer show per-item time. The duration summary reflects the entered values.

```
Đọc            [ 29 ] phút    ← cả phần
Nghe           [ 32 ] phút    ← cả phần, gồm cả SST
Nói & Viết     cộng từng câu: 77 phút
Cả bài         138 phút
```

## Steps

1. **api-client:**
   - `readingSeconds` and `listeningSeconds` on the time-frame request/response and on the template response.
   - `budgetSeconds` on `PartTimeFeasibilityResponse`.
   - Add a unit test for the types/request mapper if one exists for this area.
2. **vendor-web `features/scoretemplate`:**
   - Item table: rows whose section is READING or LISTENING hide the prep/response inputs. Show a short note pointing to
     the part time instead.
   - Time-frame form: two minute inputs (Đọc, Nghe) with the Pearson range as placeholder hint, no hard min–max. Hide the
     old Reading/Listening min–max inputs.
   - `TemplateDurationSummary`:
     - Reading and Listening show the entered budget with no "Không đạt được".
     - Speaking & Writing keep the window and fit label.
     - The total adds the three parts.
3. **tenant-web host template editor:** the same three changes. If both apps can share one component, follow
   `AGENTS.md` (domain-neutral pieces only go to `@pte/ui`).
4. **Copy:**
   - English source strings in constants.
   - Vietnamese through `adminCopy.ts` (vendor-web) and the tenant-web i18n mechanism.

## Design Constraints

- Components ≤ 150 lines, files ≤ 300; text in constants/messages; use common `@pte/ui` fields and `DurationSummary`
  as shipped.
- Inputs in minutes in the UI, seconds on the wire; convert in one helper.
- No browser testing by the agent (the user checks the UI).

## Quality/Testing State

- vitest:
  - the minutes↔seconds helper;
  - the summary totals;
  - R/L rows render without time inputs;
  - the form sends both fields.
- tsc and eslint for api-client, vendor-web and tenant-web.
- `ck:quality --gate` before marking done.
