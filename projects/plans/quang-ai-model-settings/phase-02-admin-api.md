# Phase 2: Admin API: providers, feature bindings, test, models

Repo: pte-api · Depends on: phase 1 · Status: ⬜

## Goal

PLATFORM_ADMIN can list, add and edit providers, set each feature's provider and model, set the shared backup, test
a connection and read a provider's model list. Keys are write-only.

## Endpoints (`/api/v1/ai`, `PLATFORM_ADMIN`)

| Method | Path | Purpose |
|---|---|---|
| GET | `/providers` | List: name, kind, host, region, `keyLast4`, `keySet`, features using it. Never the key |
| POST | `/providers` | Create. Needs `currentPassword` and a passing test run in the same request |
| PATCH | `/providers/{id}` | Edit name, URL, region or key. A URL, region or key change needs `currentPassword` and a passing test |
| DELETE | `/providers/{id}` | Refused with `AI_PROVIDER_IN_USE` (listing the features) while bound |
| POST | `/providers/test` | Test unsaved values, or a saved provider with optional new values, plus a model. Returns `ok`, `latencyMs`, `failureCode` |
| GET | `/providers/{id}/models` | The model list of an OpenAI-compatible provider (`GET {base}/models`). `available=false` when unreadable |
| GET | `/features` | Every binding: provider, model, whether the shared backup applies (or why not: other kind, same target), last call status |
| PUT | `/features/{feature}` | Set provider and model; must match the provider kind. `GENERATION_PICTURE` takes a model only |
| PUT | `/backup` | Set the shared backup: one OpenAI-compatible provider, a text model and a picture model |

## Steps

1. **DTOs** with Bean Validation.
   - The model name has at most 100 characters and matches `[A-Za-z0-9._:/@+-]+`.
   - Region matches `[a-z0-9]+`.
   - The URL is `https` and at most 300 characters.
2. **`ProviderAddressGuard`.**
   - Resolve the host. Refuse private, loopback, link-local and multicast addresses unless the host is in
     `AI_PROVIDER_HOST_ALLOWLIST`.
   - Never follow redirects.
   - Check at save time and again at call time, because DNS can change.
3. **Test call, by kind.**
   - OpenAI-compatible: one tiny non-streamed `/chat/completions` request with the model.
   - Azure: the token endpoint or a one-second silent clip.
   - Kokoro: its health or voices endpoint.
   - Failure codes: `UNAUTHORIZED`, `MODEL_NOT_FOUND`, `UNREACHABLE`, `ADDRESS_REFUSED`, `UNAVAILABLE`,
     `EMPTY_RESPONSE`.
4. **Re-authentication:** verify `currentPassword` through the identity module's public API. A wrong password returns
   `AI_REAUTH_FAILED` (403), and repeated failures follow the login lockout.
5. **Audit** through the existing audit log: provider created or changed (with fields and `api_key: changed`), and
   binding changed (before and after).
6. **Status.**
   - `AiOverviewService.status()` reads the bindings instead of `.env`. The fields stay additive for older clients.
   - Add `features[]` with the provider name, model, backup state, and the last call status (`OK` or `FAILED` with
     time and code; also `FALLBACK_USED` with time), recorded by phase 3.
   - Add `backup` with the provider, the models and `sameAsMainFor[]`: the features whose main equals the backup.
7. **Practice listener:** add `ai_practice_speech_listener` (`MODEL` or `AZURE`) to `PlatformSettingCatalog`.
   `AZURE` is refused while no Azure provider is bound.
8. **Picture switch:** add `ai_picture_generation_enabled` to `PlatformSettingCatalog` (category AI, boolean),
   shown on the Settings page with the other AI switches.
9. **Chat daily limit:** add `chat_daily_limit` to `PlatformSettingCatalog` (category AI, integer, min 0, 0 =
   unlimited), so it saves through the existing settings API.

## Design Constraints

- Follow `docs/CODING_STANDARDS_API.md`, `docs/API_RESPONSE_SETUP.md` and `docs/COMMON_EXCEPTION_SETUP.md`: the
  `ApiResponse` envelope, codes in constants, no try/catch in controllers.
- No endpoint returns a key or ciphertext. An integration test sets a known key and asserts that no response body
  contains it.
- A service has ≤ 5 public methods: split it into provider commands, provider queries, bindings and tests.

## Acceptance

- Adding a provider with a wrong key fails the test and nothing is saved.
- With the right key and password it is saved and `GET` shows `keyLast4` only.
- `http://10.0.0.5` and `https://localhost` are refused with `ADDRESS_REFUSED`. A host on the allowlist passes.
- Binding chat to an Azure provider is refused (wrong kind), and so is setting a Kokoro provider as the backup.
- Deleting a bound provider is refused, naming the features.

## Tests

- Controller security: 403 for a non-admin on every endpoint.
- Validation and kind matching.
- Address guard table tests: IPv4, IPv6, DNS rebinding through a stub resolver.
- Re-authentication paths.
- Audit content: no key value.
- `MockRestServiceServer` tests for the test call and the model list.

## Quality and Testing State

- Quality: [quality: skipped_by_user; decision: user_confirmed_skip]
- Testing: unit tests written and passing (ProviderCommandService, FeatureBindingService, probe, guard)
