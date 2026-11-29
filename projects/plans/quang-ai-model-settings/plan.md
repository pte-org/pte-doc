# Plan: Admin-set AI models on the AI overview page

Status: 🟡 Planned (2026-11-29)
Date: 2026-11-29
Mode: Hard (cross-repo: pte-api, pte-web; three AI clients change how they read the model)
Source: [brainstorm.md](brainstorm.md)

## Overview

A PLATFORM_ADMIN picks the model for question generation (generator, reviewer), the student chat and AI scoring on the
vendor-web "Tổng quan AI" page. The value is a platform setting, read on every AI call, so a change applies to the next
request without editing `.env` or restarting. An empty value means "use the `.env` model". URL and API key stay in
`.env` (step 2, out of scope).

## Phases

| # | Phase | Repo | Status |
|---|---|---|---|
| 1 | [Model settings: storage, validation, shared read port](phase-01-model-settings-foundation.md) | pte-api | ⬜ |
| 2 | [AI clients read the effective model per call](phase-02-clients-read-effective-model.md) | pte-api | ⬜ |
| 3 | [Gateway model list and test call](phase-03-model-list-and-test.md) | pte-api | ⬜ |
| 4 | [AI overview: model panel with edit mode](phase-04-overview-model-panel.md) | pte-web | ⬜ |
| 5 | [Verification](phase-05-verification.md) | all | ⬜ |

Phase 2 and 3 depend on 1. Phase 4 needs the response shapes of 2 (status) and 3 (list, test) and can start once
those DTOs are fixed.

## Key decisions

- **Four settings**, category `AI`, all seeded with `''` in a migration:
  `ai_generation_generator_model`, `ai_generation_reviewer_model`, `ai_chat_model`, `ai_scoring_model`.
- **New setting type `MODEL_NAME`.**
  - Blank is allowed and means "use the `.env` model". It is stored as `''`.
  - A non-blank value has at most 100 characters and matches `[A-Za-z0-9._:/@+-]+`, so it cannot carry a newline,
    spaces or JSON.
  - Today `PlatformSettingService.validateValue` rejects blank for every type; this type is the one exception.
- **Read port in `shared/ai`**, as `AiCapabilityGate` already is.
  - `AiModelSlot` (GENERATION_GENERATOR, GENERATION_REVIEWER, CHAT, SCORING) and
    `AiModelSettings.override(slot) -> Optional<String>`.
  - Implemented in billing. A failed read returns empty (the `.env` model) and logs a warning, never an error: a
    settings outage must not stop AI.
- **What the settings override:**
  - Generation: the AI gateway (Capstone) generator and reviewer models only. The CLIProxyAPI primary provider
    (`QUESTION_GEN_PRIMARY_*`) has its own URL and key and keeps its `.env` models. *(Open: question 1.)*
  - The image model is not covered.
  - Chat: `OpenAiChatClient`, the only chat client.
  - Scoring: `OpenAiCompatibleStructuredClient`, the only text scoring client under `azure-gemini`.
  - The Gemini clients and `SCORING_AI_TEXT_VENDOR` were removed on 2026-11-29 (separate cleanup commit), so chat
    and scoring always go through the AI gateway.
- **Model list:**
  - The server calls `GET {AI_GATEWAY_BASE_URL}/models` with the env key. An unauthenticated probe on 2026-11-29 got
    `401`, so the endpoint exists.
  - Failure is not an error: the response says the list is unavailable, and the UI falls back to free text.
- **Test button:** one tiny `/chat/completions` call with the chosen model to the AI gateway. It reports ok,
  latency or a failure code; nothing is saved.
- **Save:** through the existing `PUT /api/v1/platform-settings/batch`, so the settings audit log records who changed
  which model, from what to what.

## Facts found while planning

- **Generation** (`itembank/internal/generation/llm/NineRouterLlmGateway`):
  - Lines 66 and 93 already read the model per call from `QuestionGenerationProperties.Llm`.
  - `FallbackLlmGateway` wraps a primary gateway and a Capstone gateway built from two `Llm` instances.
- **Provenance:**
  - `pipeline/GeneratedQuestionWriter` line 125 records `meta.model` from the env properties, not from the model that
    actually answered. Phase 2 makes it record the effective Capstone model.
  - The primary-vs-fallback inaccuracy predates this plan and is noted, not fixed.
- **Chat** (`chat/internal/config/ChatOpenAiConfig`): passes `properties.getModel()` into the client constructor.
  - `OpenAiChatClient` already returns the served model from the response.
  - `ChatService` line 129 records failures with the env model.
- **Scoring** (`scoring/internal/config/AzureGeminiProviderConfig.vendorModelClient`): passes `gateway.getModel()` into
  `OpenAiCompatibleStructuredClient`. The served model is read from the response (line 115), so `ai_model` provenance
  already follows the real model.
- **Settings:**
  - `PlatformSettingCatalog` is 198 lines; the four definitions go through one helper (as `generationLimit` does) to
    stay under 300.
  - The generic Settings page lists only keys in `PLATFORM_SETTING_PRESENTATION`, so the new keys stay off it by
    default and are edited on the AI overview only.
- **Status:** `AiOverviewService.status()` returns `generatorModel` and `reviewerModel` from env; it gains the
  effective model, the env default and the override for all four slots.
- **Migration:** the latest on `quang/feat/maintain-v3` is V67, so the next is **V68** (re-check before creating it).

## Risks

| Risk | Level | Mitigation |
|---|---|---|
| A typo'd model breaks all generation, chat or scoring at once | HIGH | Dropdown first; Test button; the status panel shows the effective model; clearing the field restores `.env` immediately |
| Settings read inside a scoring/generation transaction while the row is missing marks it rollback-only | HIGH | Seed all four in V68; the billing reader catches and falls back to empty |
| Model list leaks the key or follows a redirect to another host | MEDIUM | Reuse the gateway `RestClient` (no redirects, key only in the header); return ids only |
| Gateway `/models` shape differs from OpenAI's `{data:[{id}]}` | MEDIUM | Parse `data[].id` leniently; any other shape = list unavailable, free text still works |
| A model changed mid-job: later items of the same job use the new model | LOW | Accepted (per call, like the AI switches); `meta.model` per item records the model actually used |
| Chat cost estimate prices are per model and do not follow the new model | LOW | Noted on the panel; prices stay in `.env` |
| Test endpoint abused to spend tokens | LOW | PLATFORM_ADMIN only, `max_tokens` small, one call per click |
