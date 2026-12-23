# Phase 4: rubric editor, objective rule cards

Repo: pte-web (vendor-web) · Status: ✅

## Goal

The rubric version editor lists the answer-key task types and lets the admin change each rule's policy, seeing the
effect on a worked example.

## Steps

1. `@pte/api-client`: types for the policy fields, `descriptionEn` and the allowed options; `RubricTaskParameters`
   gains `objectiveRule?`.
2. The editor's task type picker stops filtering out task types without traits (`RubricVersionEditor`,
   `useItemFormulaState` keep their own filter where they need traits).
3. New `_ObjectiveRuleEditor` card per task type, built only from `@pte/ui` components:
   - credit / order unit / word order as a `Select`, penalty as `IntegerInput`, floor and case as `Checkbox`;
   - only the options the API declares for the family are shown; single choice shows its rule read-only;
   - a worked example recomputed from the chosen options, plus the server's description after save;
   - "Restore Pearson" resets the task's policy (sends no `objectiveRule`).
4. `versionEditing.parametersFromRubrics` and `parametersLookValid` carry and check the policy;
   `versionDiffGroups` and `versionImpact` label `objectiveRule.*` changes.
5. The read-only rubric detail (`_ObjectiveRuleCard`) shows the generated description in the screen's locale.
6. All copy in `versionConstants` / feature messages (vi and en).

## Tests

- `versionEditing` round trip with and without a policy; validity checks.
- Worked example matches the server formula for each option (same fixtures as phase 1).
- Component test: a family shows only its declared options.

## Done when

An admin can change, save, submit and activate an objective policy from the editor, and the detail screen states it.
