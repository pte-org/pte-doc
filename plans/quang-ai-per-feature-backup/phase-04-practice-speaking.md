# Phase 4: practice speaking heard by Azure or an audio model, main and backup

Repo: pte-api · Depends on: phase 2 · Status: ✅

## Goal

Practice speaking (`PRACTICE_SCORING_AUDIO`) is scored by whatever the admin binds: Azure Speech, or a model that
hears audio. Its backup may be the other kind. Exam speaking is untouched (Azure only, phase 3).

## Today

`PracticeAiScoringService.callVendor` picks one of two routes:

- `ModelAudioScorer`, through the structured client bound to `PRACTICE_SCORING_TEXT`, when
  `properties.practiceSpeechUsesModel()` (the `ai_practice_speech_azure` setting is off);
- the Azure route otherwise.

## Changes

- **Route by the bound kind.**
  - Resolve `PRACTICE_SCORING_AUDIO`:
    - `AZURE_SPEECH` runs the Azure route with that connection;
    - `OPENAI_COMPATIBLE` runs `ModelAudioScorer` with a structured client built for that connection and model;
    - unset runs today's default: `ModelAudioScorer` on the practice content-scoring model.
  - Build the structured client from a connection, not only from a feature (`AzureGeminiProviderConfig.clientFor`).
  - Cache it by binding revision, as the other clients do.
- **Fallback across kinds.**
  - On a provider failure of the main route (`AiProviderException`), run the backup's route once.
  - Report `FALLBACK_USED` or `FAILED` on `PRACTICE_SCORING_AUDIO`.
  - The result records the scorer that answered: Azure, or `audio+<model>`.
- **Remove the setting.**
  - Remove `PracticeSpeechSettingBridge`, `practiceSpeechUsesModel` and the `ai_practice_speech_azure` catalog entry.
  - V70 already turned its value into the binding.
  - Keep `scoring.ai.practice-speech-vendor` only as the env seed of the binding.
- **"Try listening" probe.**
  - `ProviderTestRequest.audio = true`, handled by a new `AudioProbe` in `aiconfig/internal/probe`.
  - It sends a bundled 3-second WAV of a known sentence (test resource, no learner audio) with the same request
    shape `ModelAudioScorer` uses.
  - It passes when the returned transcript contains the sentence's key words.
  - Failure codes: `NO_AUDIO_SUPPORT` (400/404, or no transcript), plus the usual `UNAUTHORIZED` and `UNAVAILABLE`.
  - Timeout 60 s.

## Design constraints

- Scoring modules read connections only through `shared/ai` (`AiConnections`). No import of `aiconfig` internals.
- Exam scoring never takes this route.
- `PracticeAiScoringService` must stay within 300 lines. Put the route choice in a `PracticeSpeechRoute` class.

## Tests

- Route choice: Azure-bound, model-bound and unset.
- Fallback: model to Azure, Azure to model, both fail.
- `AudioProbeTest` (local HTTP server): a transcript passes; a text-only answer and a 400 fail with
  `NO_AUDIO_SUPPORT`.
- Regression: existing practice scoring tests keep passing with the setting removed.

## Quality / testing state

- [x] Route by bound kind
- [x] Cross-kind fallback with monitor outcomes
- [x] Setting removed; AudioProbe added
- [x] Tests green
