# Phase 6: simulator, verification and report

Repo: all · Depends on: phases 1–5 · Status: 🟡

## Goal

Prove that nothing scores differently on default parameters, that edited versions score as configured, and record it.

## Changes

- **Simulator:** the item simulator already resolves the version; confirm it uses the edited scale, texts and
  thresholds (level pickers show the effective levels; the server computes).
- **Full suites:** `./mvnw.cmd -pl app test` (report pre-existing failures separately: `EXPIRING_SOON_DAYS`, two
  Modulith violations, two files over 300 lines), vendor-web, tenant-web and api-client vitest, tsc and eslint.
- **Local check:** rebuild the local `app` container; create a draft, edit a level text, a scale and an Azure
  threshold, submit, activate on the local database; confirm the SCORER prompt got a new version and the simulator
  follows. The user checks the screens.
- **Report:** `pte-doc/plans/reports/YYMMDD-rubric-level-text-verification.md` with parity evidence and the exact
  boundary of what was checked.
- **Docs:** update `AGENTS.md` current-work snapshot.

## Quality / testing state

- [ ] Parity evidence recorded
- [ ] Suites green (pre-existing failures listed)
- [ ] Report written
