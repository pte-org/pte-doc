# Phase 5: Verification and deploy notes

Repo: all · Depends on: phases 1–4 · Status: ⬜

## Steps

1. **pte-api.**
   - Run `.\mvnw.cmd -pl app clean test`.
   - Report the old failures separately:
     - `SourceFileSizeTest` (`BrandedEmailTemplate`, `ExamPublishService`);
     - `ModuleStructureTest` (proctoring, support);
     - `expiringSoonDays` 7 vs 30.
2. **pte-web.** Run tsc, eslint and vitest for vendor-web and api-client.
3. **Local stack.**
   - Apply V69 by hand: `local-schema` skips Flyway.
   - Set `AI_SECRETS_MASTER_KEY` in `.env.local` and rebuild `app`.
   - Check:
     - the seed creates the providers;
     - the overview lists them;
     - a chat model change is used by the next message;
     - a bad key fails the test.
4. **Report.** Write `pte-doc/plans/reports/<date>-ai-provider-settings-verification.md` with the exact checks and
   what was not checked.
5. **Deploy notes** in `.env.example` and the report:
   - Generate the master key (`openssl rand -base64 32`). Add it to the VPS `.env` (mode 600) **before** the deploy.
   - The first start imports `.env`. After that, edit providers on the page, not in `.env`.
   - Losing the master key makes stored keys unreadable: re-enter them on the page.
   - Rotation: keep the old key in `AI_SECRETS_MASTER_KEY_PREVIOUS` for one deploy, and re-encrypt on startup.
   - `AI_PROVIDER_HOST_ALLOWLIST` lists internal hosts such as Kokoro.

## Quality and Testing State

- Quality: [quality: skipped_by_user; decision: user_confirmed_skip]
- Testing: full suites run; report `pte-doc/plans/reports/261130-ai-provider-settings-verification.md`
