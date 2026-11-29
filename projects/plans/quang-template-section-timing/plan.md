# Plan: Section-level timing for Reading and Listening

Status: 🟢 Done (2026-11-29; not committed) — report: pte-doc/plans/reports/261129-template-section-timing-verification.md
Date: 2026-11-29
Mode: Hard (cross-repo: pte-api, pte-web; runtime timer change)
Source: [brainstorm.md](brainstorm.md)

## Overview

Reading and Listening get **one time per part**, entered by the template author (admin on the official template, host on
a draft copied from it). The exam counts down from that number instead of summing per-item prep/response seconds.
Speaking and Writing keep per-item times. Summarize Spoken Text has no timer of its own; it shares the Listening budget
(Pearson card: "Time to answer: Not applicable").

## Phases

| # | Phase | Repo | Status |
|---|---|---|---|
| 1 | [Template part budgets: data and admin contract](phase-01-part-budgets-contract.md) | pte-api | ✅ |
| 2 | [Runtime: part budgets drive the exam clock](phase-02-runtime-part-budgets.md) | pte-api | ✅ |
| 3 | [Template editors and duration summary](phase-03-template-editors.md) | pte-web | ✅ |
| 4 | [Verification](phase-04-verification.md) | all | ✅ |

Phase 2 depends on 1. Phase 3 depends on 1's response shape only, so it can run in parallel with 2.

## Key decisions

- The new fields live in the existing `ExamTimeFrame` embeddable (`reading_seconds`, `listening_seconds`).
  - Host draft creation already copies the whole frame: `ExamDefinitionCommandService` line 92,
    `draft.setTimeFrame(source.getTimeFrame())`.
  - Anything that already reads the frame picks the fields up with it.
- **Min–max window** (confirmed 2026-11-29, reversible):
  - The "cannot fit" checks (`ExamTimeFrameActivationCheck`, `HostTemplateStandardCheck`) and the "Không đạt được"
    label stop applying to Reading and Listening.
  - The `*_min_seconds` / `*_max_seconds` columns stay in the DB, unused for those two parts, and are not dropped.
  - Speaking & Writing keep their window check.
- No Pearson range and **no whole-test ceiling** on the new fields: admins and hosts are trusted to set them (decided
  2026-11-29). Only rules: at least 60 s, and required on activation for a part that has items.
- Fallback for exams generated before this change: when a pinned budget is null, runtime uses today's row sum. No
  behaviour change for old exams.

## Facts found while planning

- `attempt/internal/service/AttemptStartFlow` (line 136–140) sets `examEndTime` = start + Σ(prep + response) over all
  items. This must become S&W sum + Reading budget + Listening budget, or the whole-test clock cuts the parts short.
- `attempt/internal/service/TimerService` runs READING section-scoped with budget = Σ(prep + response) of READING items.
  With rows at 0 the part gets 0 s: the live bug this plan fixes.
- pte-app already counts down from the live remaining seconds the server returns for each task. No client contract
  change is expected (verify in phase 4).
- Latest migration on `quang/feat/maintain-v3`: V65. The next one is **V66** (re-check before creating it).

## Risks

| Risk | Level | Mitigation |
|---|---|---|
| Budgets not pinned to the generated exam, so a running attempt reads a template edited later | HIGH | Phase 2 finds where item prep/response are pinned into the exam version and pins the two budgets beside them |
| `examEndTime` and section budgets disagree, so the global timer ends the attempt early | HIGH | One helper computes both from the same inputs; unit test the sum |
| Listening audio longer than a small budget | MEDIUM | Editor hint with the Pearson range (31–39 min) as placeholder text; no hard check |
| `PartTimeFeasibilityResponse` meaning changes and both web apps break | MEDIUM | Phase 1 adds fields additively; phase 3 updates api-client and both apps in one change |
| Migration V-number collision with another branch | MEDIUM | Re-check `db/migration` right before creating V66 |

## Standards

- pte-api: `docs/CODING_STANDARDS_API.md`, `docs/API_RESPONSE_SETUP.md`, `docs/COMMON_EXCEPTION_SETUP.md`.
- pte-web: `docs/CODING_STANDARDS_WEB.md`.
- Each phase ends with its standards checklist and a `ck:quality` gate.
