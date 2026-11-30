# Verification: AI providers, models and keys set by the admin

Date: 2026-11-30
Plan: [quang-ai-model-settings](../../projects/plans/quang-ai-model-settings/plan.md) (revision 3)
Branch: `quang/feat/maintain-v3` (pte-api, pte-web, pte-doc), after merging `origin/dev`
Scope decided by the user: unit tests run; the ck:quality gate skipped for every phase.

## Result

| Check | Command | Result |
|---|---|---|
| pte-api full suite (clean) | `mvnw -pl app clean test` | 6027 run, 5 failures, 1 error, 103 skipped. Every remaining failure predates this work (see below). |
| pte-api after the line-limit fix | `-Dtest=SourceFileSizeTest,GenerationPipeline*Test` | `GenerationPipeline.java` no longer listed; only the two old files remain |
| aiconfig unit tests | part of the suite | 52 pass |
| vendor-web typecheck | `tsc --noEmit -p apps/vendor-web` | clean |
| api-client typecheck | `tsc --noEmit -p packages/api-client` | clean |
| vendor-web lint | `eslint features/aiadmin features/commercialization` | clean |
| vendor-web unit tests | `vitest run` | 133 files, 1024 tests pass (new `tests/unit/features/aiadmin/aiConfig.test.tsx`, 7 tests) |

### Failures that already existed before this work

- `SourceFileSizeTest`: `BrandedEmailTemplate.java` (306) and `ExamPublishService.java` (322).
  - `GenerationPipeline.java` reached 303 lines with this work. It was cut back to the limit and re-tested.
- `ModuleStructureTest`: `proctoring` → `session.domain.enums.AttendanceStatus` and a `support` violation. There is no
  `aiconfig` violation.
- `BillingOverviewQueriesTest` (3 tests) and `AdminDashboardControllerTest`: `EXPIRING_SOON_DAYS` is 7 while the tests
  expect 30.

## What was built

- **pte-api**
  - New module `aiconfig`:
    - providers with AES-256-GCM keys;
    - feature bindings and the shared backup;
    - env seed on the first start;
    - snapshot cache rechecked once per second;
    - address guard (https only, no private addresses unless allowlisted);
    - connection probe and model list;
    - REST under `/api/v1/ai/providers`, `/api/v1/ai/features` and `/api/v1/ai/backup`.
  - Migration V68.
  - Generation, chat and scoring resolve their binding on every call and fall back to the shared backup on transient
    failures. Provenance records the model that actually answered.
  - New platform settings: `chat_daily_limit`, `ai_picture_generation_enabled` and `ai_practice_speech_azure`.
- **pte-web (vendor)**
  - The AI overview tab now has these cards, each edited in place:
    - AI sinh đề (generator, reviewer, picture model);
    - AI đọc đề;
    - AI chatbot (with the daily message limit);
    - AI chấm điểm (content, pronunciation, and who hears practice speaking);
    - AI dự phòng (warns when the backup equals a main model);
    - Nhà cung cấp (write-only key; test and password before a new address, region or key is saved).
  - The old status panel no longer shows models or hosts from `.env`, or the "keys live in env" note.
  - The Settings page gained the picture and practice-speech switches.
- **Deploy notes**
  - `.env.example` documents `AI_SECRETS_MASTER_KEY` (generation, loss, rotation) and `AI_PROVIDER_HOST_ALLOWLIST`.
  - Both variables are now passed to the `app` container in `docker-compose.services.yml`.

## Not verified / limitations

- **Not run:**
  - no live end-to-end call against CLIProxyAPI, Capstone, Kokoro or Azure;
  - no Postgres integration test for V68;
  - no MVC security test of the new controllers;
  - no browser check (the user tests the UI).
- **Not wired yet:**
  - Kokoro calls are not reported to the call monitor, so its status badge stays "no call yet".
  - Chat failure records still name the `.env` model.
  - `AiStatusResponse` was not extended; the UI reads `/features` and `/providers`.
- **Design differences:**
  - Who hears practice speaking is a boolean switch on the Settings page. The scoring card only shows the current
    choice, because the settings catalog has no choice type.
  - The status badges reflect the last call on the instance serving the request; they reset on restart.
- **Deploy prerequisites:**
  - Set `AI_SECRETS_MASTER_KEY` on the VPS before the first start of this version, or the page cannot store keys.
  - Add `kokoro` to `AI_PROVIDER_HOST_ALLOWLIST` if Kokoro is reached over the Docker network.
