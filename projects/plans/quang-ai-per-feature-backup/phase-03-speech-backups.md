# Phase 3: Kokoro and exam Azure fall back to a backup of the same kind

Repo: pte-api · Depends on: phase 2 · Status: ✅

## Goal

When the main Kokoro server or the main Azure account fails, the call is retried once on the feature's backup.
The admin page shows "Đang chạy dự phòng", as it does for text features.

## Changes

- **`KokoroSpeechClient.synthesize`:**
  - try `binding.primary()`;
  - on `LlmProviderException` (except a stop asked by a person), try `binding.backup()` when there is one.
  - Report to `AiCallMonitor`: `OK`, `FALLBACK_USED` with the main failure code, or `FAILED`. This follows
    `BindingLlmGateway.call`.
- **`AzureSpeechClientSource`:**
  - Build and cache a client per connection (main and backup), keyed by the binding revision.
  - Expose a fallback-aware call: the place that calls Azure (`AzureSpeechAssessor`) tries the main client, then the
    backup on a provider failure.
  - Report `OK`, `FALLBACK_USED` or `FAILED` for `SCORING_AUDIO`.
  - The per-vendor guard (retry, breaker) stays per client, so a dead main account does not trip the backup's
    breaker.
- **Probe.** `ProviderProbe` already tests Kokoro (voice list) and Azure (token), so the backup can be tested from
  the UI with no new probe.

## Design constraints

- No fallback on a non-provider failure: bad audio, silence, rubric errors.
- No key or provider message in logs; failure codes only.
- A stopped generation job never calls the backup (`GenerationStop.throwIfRequested`).

## Tests

- `KokoroSpeechClientTest`:
  - the main fails and the backup answers: `FALLBACK_USED`, audio returned;
  - both fail: `FAILED` with the backup's code;
  - no backup: `FAILED`.
- `AzureSpeechClientSourceTest` / assessor test: the same three cases. The main breaker opening does not block the
  backup.

## Quality / testing state

- [x] Kokoro fallback and monitor outcomes
- [x] Azure fallback with separate guards
- [x] Tests green
