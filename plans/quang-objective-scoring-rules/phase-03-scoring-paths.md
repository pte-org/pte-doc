# Phase 3: scorers read the pinned version

Repo: pte-api · Status: ✅ (step 4 deferred: objective evaluations have no detail field to record the policy in)

## Goal

Every path that scores an answer-key item uses the policy of the rubric version pinned for that answer.

## Paths

| Path | Where | Pin |
|---|---|---|
| Practice | `PracticeAiScoringService` (objective branch) | session's `rubricVersionPublicId` (already in the request) |
| Exam ingest | `ScoringIngestService.scoreIfObjective` | attempt's pin from `AttemptScoreContextView` |
| Host retry | `ScoringCommandService` | same attempt pin |
| Trace / explanation | `RubricRescoreService.traceOf` | answer's `rubricVersionPublicId`; the trace shows the version's rule, not the catalog's |

## Steps

1. Add a small resolver (`ObjectivePolicyResolver`) that turns (pin, task type) into a policy through
   `RubricResolver`, cached per version like `RubricScaleService`; no pin gives the catalog default.
2. Exam ingest resolves the attempt's pin once per attempt, not once per answer.
3. Replace every `objectiveScoringService.score(answer)` call with the policy overload, then remove the
   default-only overload.
4. Record the policy used in the evaluation detail (as `formCheck` does for Form), so a score can be explained after
   the active version changes.

## Tests

- Practice: a session pinned to a version with ALL_OR_NOTHING scores a partly right MC Multiple answer 0.
- Exam ingest: two attempts pinned to different versions score the same answer differently; an unpinned attempt
  scores as today.
- Trace shows the pinned version's rule code and description.

## Done when

No caller uses the defaults implicitly, and the scoring paths above are covered by tests.
