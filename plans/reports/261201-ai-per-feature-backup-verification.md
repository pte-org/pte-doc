# AI per-feature backup: verification

Date: 2026-12-01 · Plan: `pte-doc/projects/plans/quang-ai-per-feature-backup/` · Status: phases 1–5 done, phase 6 automated
checks done, manual check pending.

## What changed

- **Storage (V70).**
  - `ai_feature_bindings` gains `backup_provider_id` and `backup_model`.
  - The shared `BACKUP_TEXT` provider and model were copied into every bound text feature. `GENERATION_PICTURE` got
    the `BACKUP_PICTURE` model with the `BACKUP_TEXT` provider.
  - The `BACKUP_*` rows are deleted.
  - `PRACTICE_SCORING_AUDIO` is created from the `SCORING_AUDIO` provider when `ai_practice_speech_azure` was `true`.
    That setting is then removed.
- **Accepted kinds** (`AiFeature.acceptedKinds`), the same rule for the main provider and its backup:

  | Feature | Accepted kinds |
  |---|---|
  | `SPEECH_SYNTHESIS` | Kokoro |
  | `SCORING_AUDIO` | Azure |
  | `PRACTICE_SCORING_AUDIO` | Azure or OpenAI-compatible |
  | Every other feature | OpenAI-compatible |

  A wrong kind returns `AI_PROVIDER_KIND_MISMATCH`.
- **API.**
  - `PUT /api/v1/ai/features/{feature}` takes `backupProviderId` and `backupModel`.
  - `PUT /api/v1/ai/features/text-backup` puts one backup on every bound text feature and bumps the revision once.
  - The old `PUT /api/v1/ai/backup` is removed.
  - `POST /api/v1/ai/providers/test` takes `audio: true`. `AudioProbe` sends a bundled recording ("The library opens at
    nine o'clock") as `input_audio` and checks the transcript for its key words.
  - A model that does not hear the recording fails with `NO_AUDIO_SUPPORT`.
- **Runtime fallbacks.**
  - **Kokoro:** falls back to its backup Kokoro and reports `FALLBACK_USED`. A stop request is checked before the
    backup call.
  - **Exam Azure:** retries on the backup account through a separate client, for the whole answer. A bad recording is
    not retried.
  - **Practice speaking (`PracticeSpeechRouter`):**
    - When bound, it uses the main provider by kind, then falls back to the backup even when the backup is a different
      kind.
    - When unbound, it uses the model if one is set, otherwise Azure.
    - The connection is pinned with `SpeechConnectionScope`.
- **Admin UI (vendor-web).**
  - Each edit panel has an editable backup section that can be turned off.
  - The backup section of a text feature offers "Áp dụng dự phòng này cho mọi tính năng văn bản" behind a
    confirmation.
  - Each side has its own test:
    - picture features: "Thử vẽ ảnh";
    - a practice-speaking model: "Thử nghe audio";
    - everything else: a connection test.
  - Practice speaking is a normal row now.
  - The Backup tab is removed.
  - The "Dự phòng" column reads each feature's own backup.

## Deviations from the plan

- The `BACKUP_TEXT` and `BACKUP_PICTURE` enum values were removed outright rather than deprecated.
- The apply-to-all endpoint is `/features/text-backup`.
- A kind error uses the existing code `AI_PROVIDER_KIND_MISMATCH` rather than a new `AI_BACKUP_KIND_INVALID`.

## Checks run

| Check | Result |
|---|---|
| `mvnw -pl app clean test` | 6050 tests, 5 failures, 1 error, 103 skipped |
| Targeted aiconfig, Kokoro, Azure and practice-scoring tests | Pass |
| vendor-web `tsc --noEmit` and `eslint features/aiadmin tests/unit/features/aiadmin` | Clean |
| vendor-web `vitest run tests/unit/features/aiadmin` | 77 / 77 pass |
| api-client `tsc --noEmit` | Clean |
| V70 applied by hand to the local DB (`local-schema`); app container rebuilt and healthy | Done |

All six backend failures are pre-existing and outside this change:

- `BillingOverviewQueriesTest` (3 tests) and `AdminDashboardControllerTest`: `EXPIRING_SOON_DAYS` is 7, but the tests
  expect 30.
- `ModuleStructureTest`: `proctoring` uses `session`'s `AttendanceStatus`.
- `SourceFileSizeTest`: `BrandedEmailTemplate.java` has 306 lines and `ExamPublishService.java` has 322.

## Not verified

- No browser check, per the team's rule.
- Live audio probe against a real audio model.
- A real Kokoro or Azure outage switching to the backup.
- V70 through Flyway. It drops `ck_ai_feature_bindings_feature`, which V69 created, so a Flyway-managed database
  matches. It was applied by hand on the local `local-schema` database, where Hibernate names the constraint
  `ai_feature_bindings_feature_check`.
