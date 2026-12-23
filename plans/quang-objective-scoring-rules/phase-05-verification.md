# Phase 5: verification and docs

Repos: all · Status: 🟡 automated done, manual pending

## Automated

- pte-api: `.\mvnw.cmd -pl app clean test` (full suite; report pre-existing failures separately).
- pte-web: vendor-web `tsc --noEmit`, eslint on changed files, vitest `tests/unit/features/scoringrubric`.

## Manual (local stack)

1. Create a version with MC Multiple set to ALL_OR_NOTHING and Re-order set to POSITIONS; activate it.
2. In pte-practice, answer MC Multiple partly right and Re-order with one paragraph out of place; check the item
   scores against the worked examples in the editor.
3. Schedule a short exam pinned to that version; submit the same answers; check the item scores and the host's
   score explanation (rule and description of the pinned version).
4. Activate a version back on the defaults; a new practice session scores as before the change.

## Docs

- Report: `pte-doc/reports/YYMMDD-objective-scoring-rules-verification.md`.
- `AGENTS.md` current work snapshot: the `objectiveRule` key, its families and defaults.
