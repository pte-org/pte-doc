# Brainstorm: Admin-set AI models on the AI overview page

Date: 2026-11-29 · Author: quang · Status: decided 2026-11-29 · Next: `/ck:plan`

## Request

A PLATFORM_ADMIN changes the AI service URL and model names (question generation: generator/reviewer; chatbot;
scoring) on the vendor-web "Tổng quan AI" page, without editing `.env` or restarting.

- Step 1: only the non-secret values.
- Step 2 (after the demo): API keys, encrypted in the DB.

## Finding that reshapes step 1: URL and key are a pair

- The API key in `.env` belongs to the provider behind the current URL.
- If the URL is changed to another provider while the env key stays, every AI call fails authentication.
- So **changing the URL belongs with step 2 (keys)**. Step 1 is **models only**.
- The URL stays shown read-only, as today.

## How each client reads its model today

| Feature | Model | URL / key |
|---|---|---|
| Question generation, `NineRouterLlmGateway` (generator, reviewer) | read **per call** from properties (lines 66, 93) | baked into the `RestClient` at startup |
| Question generation, image model | per call | startup |
| Chatbot, `ChatGeminiConfig` / `ChatOpenAiConfig` | passed to the client constructor at startup | startup |
| Scoring, `OpenAiCompatibleStructuredClient` (gateway) / Gemini | passed to the constructor at startup | startup |

Generation needs one changed read. Chat and scoring need their clients to take the model per request (a small
refactor: a `Supplier<String>` instead of a final field).

## Options

| | A. Platform settings (recommended) | B. Own table `ai_model_overrides` | C. Leave in `.env`, document the restart |
|---|---|---|---|
| Storage | reuse `platform_settings` + the existing settings page/API | new entity, endpoints, audit | none |
| UI | "Chỉnh sửa" on the AI overview cards, or a group on Settings | new form | none |
| Cost | low | medium | zero |
| Risk | low; empty value falls back to env | low | zero, but needs SSH for every change |

**Recommendation: A.**
- Keys: `ai_generation_generator_model`, `ai_generation_reviewer_model`, `ai_chat_model`, `ai_scoring_model`. Empty
  means "use the `.env` value".
- Seed every new setting in a migration. A setting read while missing marks the transaction rollback-only (lesson from
  2026-11-27).

## Guard rails

- **Free text vs list:**
  - Prefer a dropdown from the gateway's model list (OpenAI-compatible `GET /v1/models`, if 9router serves it).
  - Fall back to free text with a "Test" button that sends one tiny request with the new model before saving. Reuse the
    prompt-test plumbing.
- **Audit:** who changed which model, from what to what. The existing settings audit covers this if option A is used.
- **Provenance:**
  - Every generated question already records `meta.model.generator/reviewer`.
  - Scoring records `ai_model`.
  - So a model change is traceable in old results. Keep it that way.
- **Cache:** settings are read per call (as the AI switches are), so a change applies to the next request with no
  restart. Jobs already running keep the model they started with only if the pipeline reads it once per job. Check this
  in plan.

## Out of scope (step 2, after the demo)

- URL and API key together.
- Write-only key field, encrypted at rest with a master key from `.env`.
- "Test connection" before saving; audit; `.env` stays the fallback.
- Client rebuild on change for generation, chat and scoring.

## Decisions (2026-11-29)

1. **Step 1 is models only.** The URL stays read-only and moves to step 2 together with the key.
2. **All three features:** generation (generator, reviewer), chatbot and scoring. Chat and scoring clients are
   refactored to read their model per request.
3. **Input:**
   - A dropdown filled from the gateway's model list, fetched server-side with the env key.
   - `GET {base}/models` answers `401` without a key, so the endpoint exists. Confirm the response shape in plan.
   - Free text stays as a fallback when the list cannot be read, with a "Test" button that sends one tiny request before
     saving.
4. **Storage:** option A, platform settings. An empty value means the `.env` model.
