# Phase 6: verification and docs

Repo: all · Depends on: phases 1 to 5 · Status: 🟡 automated checks done, manual check pending

## Automated

- **pte-api:**
  - `.\mvnw.cmd -pl app clean test`.
  - Report the known failures separately: `EXPIRING_SOON_DAYS`, the two Modulith violations, the two files over
    300 lines.
  - Run the migration test on the throwaway Postgres DB.
- **pte-web:** `tsc`, `eslint` and `vitest` for vendor-web and api-client.

## Local check (operator)

1. Apply V70 to the local database by hand. The `local-schema` profile skips Flyway: run the SQL, then rebuild and
   restart the `app` container.
2. Check that the shared backup configured before the upgrade now appears on every text feature and on the picture
   feature.
3. Set a different backup on one feature (for example chat). Check that the others keep theirs.
4. Kokoro: set a backup Kokoro server and stop the main one (wrong URL). Generate one listening question. The row
   shows "Đang chạy dự phòng" and the audio is made.
5. Exam Azure: the same with a wrong key on the main account.
6. Practice speaking:
   - Bind a model, run "Thử nghe audio", score one practice answer.
   - Then make the model fail with Azure as the backup, and check the answer is scored by Azure.
7. "Áp dụng cho mọi tính năng văn bản": all text rows change; Kokoro, Azure and practice speaking do not.

## Docs

- Report `pte-doc/plans/reports/YYMMDD-ai-per-feature-backup-verification.md`, with commands, results and the
  manual check.
- Update `AGENTS.md` (current snapshot):
  - per-feature backup;
  - `PRACTICE_SCORING_AUDIO` replaces `ai_practice_speech_azure`;
  - V70.
- Mark [quang-ai-model-settings](../quang-ai-model-settings/plan.md) "one shared backup" as superseded by this plan.

## Quality / testing state

- [x] Full suites run and reported
- [ ] Manual check done
- [x] Report and AGENTS.md updated
