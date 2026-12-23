# Phase 1: rule policy model and defaults equal to today

Repo: pte-api · Status: ✅

## Goal

A pure model of each answer-key rule's policy, and scorers that take it as input, with defaults that reproduce
today's scores exactly.

## Steps

1. Add `ObjectiveRulePolicy` (record) in `com.pte.scoring.rubric`, beside `ObjectiveRule`:
   `credit` (PARTIAL, ALL_OR_NOTHING), `wrongPenalty` (int), `orderUnit` (ADJACENT_PAIRS, POSITIONS,
   ALL_OR_NOTHING), `caseSensitive`, `wordOrder` (IN_ORDER, ANY_ORDER). The item score is always floored at 0. Only the fields of the task's family are
   meaningful; the others keep their default.
2. Give each catalog entry in `ObjectiveRubrics` its family and default policy; keep `ObjectiveRule.code` for the
   family so existing traces keep their code.
3. Change `OptionAnswerScorer` and `ReferenceAnswerScorer` to take the policy:
   - choices with penalty: `points = right − wrongPenalty × wrong`, floored at 0;
     ALL_OR_NOTHING gives 100 only when every right option and no wrong one is chosen;
   - order: ADJACENT_PAIRS (today), POSITIONS (paragraphs in their correct position ÷ count), ALL_OR_NOTHING;
   - gaps: PARTIAL (today) or ALL_OR_NOTHING; typed gaps compare case-sensitively when asked;
   - dictation: IN_ORDER (LCS, today) or ANY_ORDER (multiset intersection); case-sensitive when asked.
4. `ObjectiveScoringService.score(answer, policy)`; the old `score(answer)` delegates with the defaults until
   phase 3 moves every caller.

## Tests

- A table test over all twelve task types: default policy gives the same score as the current scorers for the
  existing fixtures (equivalence ratchet).
- One test per new option (ALL_OR_NOTHING, penalty 0 and 2, POSITIONS, ANY_ORDER, case-sensitive).

## Done when

The scorers accept a policy, defaults are byte-for-byte equal to today, and `RubricScoreSingleSourceTest` and the
architecture ratchets still pass.
