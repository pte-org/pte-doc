# Phase 5: Verification

Repo: all · Depends on: phases 1–4 · Status: ⬜

## Steps

1. **pte-api.**
   - Run `.\mvnw.cmd -pl app clean test`, using `clean` because of the stale classes from the VS Code Java server.
   - Report the pre-existing failures separately:
     - `SourceFileSizeTest` (`BrandedEmailTemplate`, `ExamPublishService`);
     - `ModuleStructureTest` (proctoring, support);
     - `expiringSoonDays` 7 vs 30.
2. **pte-web.** Run `pnpm` tsc, eslint and vitest for vendor-web and api-client.
3. **Local stack.**
   - Apply V68 by hand: `local-schema` skips Flyway.
   - Rebuild the `app` container.
   - Check the following:
     - `GET /api/v1/ai/status` returns four slots.
     - `GET /api/v1/ai/models` returns the gateway list or `available=false`.
     - Set `ai_chat_model` and send one chat; the log shows the new model. Clear it; the log shows the env model.
4. **Report.** Write `pte-doc/plans/reports/261129-ai-model-settings-verification.md` (adjust the date) with the
   exact checks run, the gateway `/models` shape observed, and anything not checked.
5. **Docs.** Add a short note to `.env.example` near `AI_GATEWAY_MODEL`: the models can be overridden on the AI
   overview page, and empty there means this value.

## Quality and Testing State

- Quality: not evaluated
- Testing: not started
