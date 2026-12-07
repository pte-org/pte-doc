# Brainstorm: Section-level timing for Reading and Listening

Date: 2026-11-29 · Author: quang · Next: `/ck:plan` on this file

## Problem

Pearson times Reading and Listening as whole parts and gives none of their task types its own time. On Pearson's
format page every Listening task, Summarize Spoken Text (SST) included, shows "Time to answer: Not applicable". The template still asks for prep/response seconds on every row, for every skill.

- **Runtime:** `attempt/internal/service/TimerService` already runs READING as one shared budget.
  - The budget is the **sum of the READING rows' `prep + response`**.
  - The per-row columns therefore decide the length of the whole part.
  - A template with those rows at 0 gives the Reading part **0 seconds**. This is a live bug, not only a display issue.
- **Listening:** still timed per item.
- **Duration panel:**
  - "Thời lượng dự kiến" compares the summed rows with the `ExamTimeFrame` min–max window and reports "Không đạt được".
  - That window is only a check. The exam app never uses it as time.

## Decisions (agreed 2026-11-29)

| Topic | Decision |
|---|---|
| Who sets the time | The admin sets it on the official template. A host copies the official template into a draft and edits it freely, these times included. Same editor rules on both sides. |
| Min–max window | **No longer a constraint.** The author enters the actual time of the part, and the exam app counts down from that number instead of a row sum. |
| Reading | One field: the shared time of the Reading part. |
| Listening | One field, like Reading: every Listening task, **SST included**, shares one budget (Pearson's SST card: "Time to answer: Not applicable"). SST has no timer of its own; chosen for simplicity on 2026-11-29. |
| Speaking / Writing | Unchanged: per task type prep/response seconds; their part total is still the row sum. |
| Attempts in progress | Part times are pinned when the exam opens (snapshot). Editing a template later does not move a running attempt. |

## How the author enters it (proposed editor)

```
Đọc            [ 29 ] phút                    ← one field, the whole part
Nghe           [ 32 ] phút                    ← one field, the whole part, SST included
Nói & Viết     cộng từng câu: 77 phút         ← read-only sum, per-row columns as today
Cả bài         138 phút
```

- Every Reading and Listening row hides its prep/response columns.

## Proposed shape

- **Data:**
  - `exam_definitions` gains `reading_seconds` and `listening_seconds`.
  - Migration backfill: `reading_seconds` = today's Reading row sum, falling back to the old window max if that is 0;
    `listening_seconds` = today's Listening row sum, with the same fallback.
  - The old `ExamTimeFrame` min/max columns for Reading/Listening become unused. Decide in /ck:plan whether to drop them.
- **Host copy:** the "create draft from official template" path must copy the two new fields.
- **Runtime:**
  - `TimerService` reads the pinned part budgets instead of `sectionBudgetSeconds()`.
  - LISTENING joins the section-scoped set exactly as READING works today: one clock that starts at the first item of
    the part.
  - No carve-out, so no pause/resume bookkeeping is needed.
- **Exam end time:** check how `examEndTime` / the whole-attempt deadline is derived today. It must be the sum of the
  three part totals above, or the global timer will cut the part budgets short.
- **Client (pte-app):** no contract change expected. It already receives the live remaining seconds per task, as it
  does for Reading. Verify the Listening screens' audio and auto-advance against a shared budget.
- **Web:**
  - vendor-web template editor and duration panel as sketched above.
  - The same editor in tenant-web for host drafts.
  - api-client types for the new fields.

## Risks

- **SST now competes for the shared clock.** A student can spend most of the Listening budget on the SST summary.
  That follows Pearson's card, but the template author must set enough time for it.
- **A shared Listening budget smaller than the audio** of the drawn items ends the part mid-audio. A warning would need
  media durations at draw time.
- **Snapshot pinning:** confirm where the exam blueprint is pinned (`ExamBlueprintAssembler` / snapshot) and add the
  budgets there.
- **Feasibility response** (`PartTimeFeasibilityResponse`) changes meaning, so update api-client and both web apps
  together.

## Open points for /ck:plan

- Drop or keep the old min–max window columns and the "Không đạt được" check?
- Does any report or analytics code read per-item Reading/Listening seconds? Grep before hiding the columns.

## Sources

- [PTE Academic test format: Listening, Summarize Spoken Text tab](https://www.pearsonpte.com/pte-academic/test-format/listening/?tab=1.-summarize-spoken-text):
  - Part 3 is 31–39 min across 8 task types.
  - For SST, 60–90 s is the audio length and the card says "Time to answer: Not applicable", like every other Listening
    task. The body text's "10 minutes to listen and write" is not modelled as a separate timer.
  - The other seven task types list only an audio length.
- [PTE Academic Score Guide (July 2025)](https://pearsonpte.com/ctf-assets/yqwtwibiobs4/WUcBAMkYCC9Dj5vs2HfVA/941d88d07ba7c2a5007f7ce1b18eedbf/Score_Guide__Test_Taker__-_PTE_Academic_-_July_2025__web_.pdf):
  Part 3 Listening ≈ 31–39 min.
