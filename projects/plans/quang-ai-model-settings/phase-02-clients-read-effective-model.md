# Phase 2: AI clients read the effective model per call

Repo: pte-api · Depends on: phase 1 · Status: ⬜

## Goal

Every gateway call for generation (Capstone), chat and scoring sends `override(slot)` when set, otherwise the `.env`
model. The AI overview status shows all four slots: effective model, env default and override.

## Steps

1. **Generation.**
   - Add `itembank/internal/generation/llm/EffectiveModels` (or similar): `generator()` and `reviewer()` return the
     override or `llm.getGeneratorModel()` / `llm.getReviewerModel()`.
   - Only the Capstone `NineRouterLlmGateway` gets it. The primary (CLIProxyAPI) instance keeps its env `Llm`, unless
     validation question 1 says otherwise.
   - Wire it in `QuestionGenerationConfig` where the two gateways are built.
   - Replace lines 66 and 93 with one private `modelFor(role)`.
2. **Generation provenance.** `GeneratedQuestionWriter` records `meta.model.generator/reviewer` from the same resolver,
   not from the properties.
3. **Chat.**
   - `OpenAiChatClient` takes a `Supplier<String> model` instead of a final `String`.
   - `ChatOpenAiConfig` passes `() -> settings.override(CHAT).orElse(properties.getModel())`.
   - `ChatService` line 129 records failures with the same effective model; expose it through a small
     `ChatModelResolver` in `chat/internal/config`.
4. **Scoring.**
   - `OpenAiCompatibleStructuredClient` takes a `Supplier<String>`.
   - `AzureGeminiProviderConfig.vendorModelClient` passes the override-or-`gateway.getModel()` supplier.
5. **Status.** Extend `AiStatusResponse` additively with `models: List<ModelSlotStatus>`.
   - `ModelSlotStatus(slot, effective, envDefault, override, editable, note)`.
   - `editable` is false for CHAT when chat is disabled in `.env`, and for SCORING when `SCORING_AI_PROVIDER` is not
     `azure-gemini` (no AI scoring wired).
   - Keep `generatorModel` and `reviewerModel`, now effective values, for older clients.
   - Read chat and scoring facts through their module's public surface. Use a small `*ModelInfo` port, not
     `internal` classes.

## Design Constraints

- `docs/CODING_STANDARDS_API.md`: constructor injection, ≤ 300 lines, `internal/**` packages ≤ 15 classes. `llm/`
  has 12 classes now; `chat/internal/config` and `scoring/internal/vendor/gemini` must be checked before adding.
- The model is resolved **per call**. Do not cache it in a field.
- Never log a key or URL with the model. Existing logs already print `model=`, which is fine.
- Startup validation of the env models (`ChatAiPropertiesValidator`, scoring gateway model non-blank) stays: env
  remains the required fallback.

## Acceptance

- With no override, every request body carries the env model, as before.
- With `ai_chat_model = X`, the next chat request body has `"model":"X"` without a restart, and clearing it goes back
  to env.
- The same holds for scoring and the generation generator and reviewer.
- A generated question's `meta.model` equals the model sent.
- `GET /api/v1/ai/status` returns four `models` entries.

## Tests

- Unit tests for each client: a supplier switching between calls changes the body.
- `GeneratedQuestionWriter` test for `meta.model` under an override.
- `AiOverviewService` test for the four slots, including SCORING not editable under the stub provider.
- `FallbackLlmGateway` test: the primary still sends its env model.

## Quality and Testing State

- Quality: not evaluated
- Testing: not started
