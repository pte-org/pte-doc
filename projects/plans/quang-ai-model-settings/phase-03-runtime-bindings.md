# Phase 3: Runtime: every AI client reads its binding, with backup

Repo: pte-api · Depends on: phase 1 · Status: ⬜

## Goal

Every AI call uses the feature's current binding, and an OpenAI-compatible call falls back to the shared backup when
the main provider fails. No call needs a restart to see a change.

## Steps

1. **Shared pattern:** `BoundClientCache<T>` in each module's internal config.
   - Built from `AiConnections.resolve(feature)`.
   - Rebuilds the client only when the binding version changes.
   - Returns `primary` and an optional `backup` client. The backup is absent for Azure and Kokoro, and when it equals
     the main target.
2. **Pictures.**
   - `MediaRenderer` draws through the `GENERATION_PICTURE` binding with backup.
   - It records `meta.imageModel` as the model that actually drew the picture.
   - It reads `ai_picture_generation_enabled` from the setting per job; an unset setting falls back to
     `QUESTION_GEN_PICTURE_ENABLED`.
3. **Generation.**
   - `QuestionGenerationConfig` builds a `BindingLlmGateway`. Per call it resolves `GENERATION_GENERATOR`,
     `GENERATION_REVIEWER` or `GENERATION_PICTURE` and runs `FallbackLlmGateway` over primary and backup.
   - `GeneratedQuestionWriter` records the model that answered: the gateway returns it with the text.
4. **Speech synthesis.** `KokoroSpeechClient` takes its URL and key from `SPEECH_SYNTHESIS` per call.
5. **Chat.**
   - `ChatOpenAiConfig` exposes a `ChatAiClient` that resolves `CHAT` per call and tries the backup on transient
     failures: `TIMEOUT`, `NETWORK_ERROR`, `RATE_LIMITED`, `UNAVAILABLE`, `AUTH_FAILED`.
   - It is still one student charge, and the refund rules do not change.
6. **Chat daily limit.** `ChatQuotaService` reads `chat_daily_limit` from the setting per message, falling back to
   `chat.ai.daily-limit`.
7. **Scoring.**
   - `AzureGeminiProviderConfig` builds a `StructuredModelClient` that resolves `SCORING_TEXT` per call, with backup,
     each side wrapped in its own `ProviderGuard`.
   - Practice speaking heard by the model uses the same client, so it gets the fallback too.
   - `AzureSpeechRestClient` resolves `SCORING_AUDIO`. With no Azure binding, the pronunciation scorers report
     `AI_SCORING_AUDIO_NOT_CONFIGURED`, which the host can retry later.
   - Content scorers keep working.
   - Startup no longer requires the Azure key.
   - Practice routing reads `ai_practice_speech_listener` per request instead of `scoring.ai.practice-speech-vendor`.
8. **Last call status.** Each wrapper records in memory, per feature, `OK`, `FAILED(code)` or `FALLBACK_USED`, with
   the time. The overview status reads it. Nothing is persisted.
9. **Provenance.** Generation `meta.model`, chat `model` and scoring `ai_model` record the provider and model that
   actually answered, including on backup.

## Design Constraints

- `docs/CODING_STANDARDS_API.md`. Check the `internal/**` counts before adding: `llm/` has 12 classes,
  `scoring/internal/vendor/gemini` is close to its limit, and `chat/internal/config` must be checked too.
- The backup is tried at most once per call and never for a content block or a bad request.
- The live generation view restarts its stream on fallback, as `FallbackLlmGateway` already documents.

## Acceptance

- Changing the chat model through the API makes the next chat request carry it, with no restart.
- With a broken main provider and a working backup, chat answers and the stored model is the backup's.
- A changed key is used by the next call; an old client is not reused after a save.
- Scoring with a text backup survives a main-provider 503, and the stored `ai_model` is the backup's.
- With main = backup (the state right after the seed), a failure does not call the same target twice.
- With no Azure binding, an essay is still scored; Read Aloud reports `AI_SCORING_AUDIO_NOT_CONFIGURED`.

## Tests

- Per client: the binding changes between calls; a fallback on each transient reason; no fallback on content block.
- `GeneratedQuestionWriter` records the answering model; `MediaRenderer` records the model that drew the picture,
  including on backup.
- `ChatQuotaService` honours the setting (0 = unlimited).
- Regression: the existing chat and scoring suites pass unchanged.

## Quality and Testing State

- Quality: [quality: skipped_by_user; decision: user_confirmed_skip]
- Testing: unit tests written and passing (binding clients for chat, scoring, generation; config tests updated)
