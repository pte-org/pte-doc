# Phase 3: Gateway model list and test call

Repo: pte-api · Depends on: phase 1 · Status: ⬜

## Goal

The admin can see which models the AI gateway offers, and can try a model with one tiny call before saving it.

## Steps

1. **`GET /api/v1/ai/models`** in `AiAdminController` (`PLATFORM_ADMIN`).
   - Calls `GET {llm.baseUrl}/models` with the Capstone gateway `RestClient`, which already sends the key in the
     header and does not follow redirects. The timeout is 5 s.
   - Parse `data[].id` and return `AiModelListResponse(available, models[])`, sorted and de-duplicated, capped at 200.
   - Any failure (401, timeout, unexpected shape) returns `available=false` and an empty list, with a warning log
     (status code only).
   - Confirm the real response shape against the gateway with the env key during implementation, and record it in the
     phase notes.
2. **`POST /api/v1/ai/models/test`** with body `{model}` (`PLATFORM_ADMIN`).
   - Validate the model name with the same rule as phase 1.
   - Send one non-streamed `/chat/completions` request to the AI gateway: system "Reply with the word OK.", user "OK",
     a small `max_tokens`, and no `response_format`, so a model without JSON mode still passes.
   - Return `AiModelTestResponse(ok, servedModel, latencyMs, failureCode)`. The failure code is one of `UNAUTHORIZED`,
     `MODEL_NOT_FOUND` (404 or 400 naming the model), `UNAVAILABLE` or `EMPTY_RESPONSE`, reusing `LlmFailureType`
     where it fits.
   - Do not record the test in generation usage, quota or jobs.
3. Put the transport in `itembank/internal/generation/llm`, for example `GatewayModelCatalog`.
   - Check the package class count first, and move the new class to a sibling package if it would pass 15.
4. Add error messages and codes to the itembank generation constants.

## Design Constraints

- `docs/CODING_STANDARDS_API.md`, `docs/API_RESPONSE_SETUP.md` (envelope), `docs/COMMON_EXCEPTION_SETUP.md`.
- Never return or log the key, the full URL with credentials, or the gateway's error body.
- The test call is the only side effect. It is not retried (one click = one call).
- The list and test go to the AI gateway URL. If `SCORING_AI_GATEWAY_BASE_URL` points elsewhere, the scoring slot's
  dropdown and test do not apply. Phase 4 shows free text only for that slot, flagged by `ModelSlotStatus.note`.

## Acceptance

- With a valid env key, the list returns at least the current env model.
- With a bad key, the list returns `available=false` and HTTP 200.
- The test returns `ok=true` for the env model and `MODEL_NOT_FOUND` for a nonsense name.
- A non-admin gets 403 on both endpoints.

## Tests

- `MockRestServiceServer` tests: list parsing, bad shape, 401 and timeout; test call ok, 404 and empty.
- Controller security test for both endpoints.

## Quality and Testing State

- Quality: not evaluated
- Testing: not started
