# Phase 1: Model settings: storage, validation, shared read port

Repo: pte-api · Depends on: none · Status: ⬜

## Goal

The four model settings exist, can be saved (blank included) through the existing settings API, and any module can
read the override for a slot without reaching into billing internals.

## Steps

1. **Migration `V68__ai_model_settings.sql`.** Re-check the latest version number first.
   - Seed `ai_generation_generator_model`, `ai_generation_reviewer_model`, `ai_chat_model` and `ai_scoring_model` with
     value `''`, using the `WHERE NOT EXISTS` pattern of V64.
   - Each description says that empty means the `.env` model.
2. **Catalog** (`billing/internal/constant/PlatformSettingCatalog`).
   - Add `TYPE_MODEL_NAME = "MODEL_NAME"` and the scope `IMMEDIATE`.
   - Add one helper `aiModel(key, impact)` and four definitions built with it: category `AI`, default `""`, editable,
     no restart.
   - Add them to `ACTIVE_DEFINITIONS`. Keep the file under 300 lines.
3. **Constants** (`BillingConstants`).
   - The four keys.
   - `MODEL_NAME_MAX_LENGTH = 100`.
   - The pattern `[A-Za-z0-9._:/@+-]+`.
4. **Validation** (`PlatformSettingService.validateValue`).
   - For `MODEL_NAME`: blank → `""`; otherwise trim, check the length and the pattern, and use the existing
     `PLATFORM_SETTING_VALUE_INVALID` on failure.
   - The blank check for the other types does not change.
5. **Read** (`BillingSettingsService`): add `Optional<String> aiModelOverride(String key)`, which returns empty for a
   missing row or a blank value.
6. **Shared port** (`shared/ai`).
   - Add the enum `AiModelSlot` (GENERATION_GENERATOR, GENERATION_REVIEWER, CHAT, SCORING).
   - Add the interface `AiModelSettings { Optional<String> override(AiModelSlot slot); }`.
7. **Implementation** (`billing/BillingAiModelSettings`).
   - Maps the slot to its key and calls `aiModelOverride`.
   - Catches `RuntimeException`, logs a warning with the key and the exception class (never the value), and returns
     empty.
8. **api-client type.** Add `"MODEL_NAME"` to `PlatformSettingValueType` in pte-web (`packages/api-client`). This is
   one line; it can go in phase 4.

## Design Constraints

- Follow `docs/CODING_STANDARDS_API.md`.
  - Messages and codes go in `*Constants`.
  - Use an injected `Clock` if time is needed (it is not expected).
  - Files stay ≤ 300 lines.
  - `internal/**` packages hold ≤ 15 classes.
- Keep module boundaries: itembank, chat and scoring depend only on `shared/ai`, never on `billing.internal`.
- Preserve the existing settings API shape and error codes (`docs/API_RESPONSE_SETUP.md`,
  `docs/COMMON_EXCEPTION_SETUP.md`).
- Never log a model value read from the DB together with a key or URL.

## Acceptance

- Saving `""` through `PUT /api/v1/platform-settings/batch` succeeds for a model key and stays `""`.
- Saving `"gpt 5"` (a space), a newline or 101 characters returns `PLATFORM_SETTING_VALUE_INVALID`.
- Blank on a non-model setting is still rejected.
- `BillingAiModelSettings.override` returns empty for blank, the value when set, and empty (no throw) when the read
  fails.
- The settings audit records a model change.

## Tests

- `PlatformSettingServiceTest`: the model-name cases above.
- `BillingAiModelSettingsTest`: set, blank and failing read.
- A catalog test: all four keys are present and editable, and the file size ratchet still passes.

## Quality and Testing State

- Quality: not evaluated
- Testing: not started
