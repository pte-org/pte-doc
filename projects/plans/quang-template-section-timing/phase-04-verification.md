# Phase 4: Verification

Repos: pte-api, pte-web, pte-app (read-only check) · Depends on: phases 1–3

## Steps

1. **pte-api:** `.\mvnw.cmd -pl app clean test`. Report failures that also existed before the change separately.
   Known ones: `EXPIRING_SOON_DAYS`, two Modulith violations, two files over 300 lines.
2. **pte-web:** tsc, eslint and vitest for api-client, vendor-web and tenant-web.
3. **Local stack:**
   - Apply V66 by hand (`local-schema` skips Flyway).
   - Rebuild the `app` container.
   - Check that the standard template's backfilled budgets are non-zero.
4. **Runtime check:**
   - Generate an exam from a template with Reading 29 min and Listening 32 min, then start an attempt.
   - Read `examEndTime` and the first Reading/Listening task's `responseSeconds` from the API.
   - The user checks the exam app UI.
5. **pte-app:** read the Listening screens' use of `responseSeconds` to confirm a shared, shrinking value works. Report
   findings; do not change the app unless something breaks.
6. **Report:** `pte-doc/plans/reports/261129-template-section-timing-verification.md`.

## Quality/Testing State

- Every command's exact output boundary is reported. Skipped checks are stated.
