# Phase 4: AI overview: model panel with edit mode

Repo: pte-web (vendor-web, packages/api-client) · Depends on: phases 2 and 3 (DTO shapes) · Status: ⬜

## Goal

On "Tổng quan AI", a "Model AI" panel lists the four slots with their effective model. "Chỉnh sửa" turns each editable
row into a picker, and saving applies immediately.

## Steps

1. **api-client.**
   - Add `ModelSlotStatus` and `models` to `AiStatusResponse`.
   - Add `AiModelListResponse` and `AiModelTestResponse`, and `"MODEL_NAME"` to `PlatformSettingValueType`.
   - Add the endpoints `getAiModels()` and `testAiModel(model)`.
2. **Panel** `features/aiadmin/components/_AiModelsPanel.tsx`, placed beside or under the status panel.
   - Read mode shows each row's label, effective model in mono, and a chip: "Mặc định (.env)" or "Đã đổi".
   - Edit mode, following the edit/save pattern of the limits panel (`useLimitsEditing`): add `useModelsEditing`.
     - A combobox lists the gateway models; typing is always allowed.
     - When `available=false`, a hint says the list could not be loaded and to type the model name.
     - "Dùng mặc định" clears the value.
     - The "Thử" button calls the test endpoint and shows ok with its latency, or the failure code in words.
   - Save sends one `PUT /platform-settings/batch` with only the changed keys, then refetches the status.
   - Saving is allowed without a test. The test is advisory.
   - Rows with `editable=false` stay read-only and show the note, for example "Chấm điểm AI chưa bật" or
     "Chatbot đang tắt".
3. **Status panel.** The generator and reviewer facts now show the effective model. Drop them if the new panel already
   shows them, so the two panels do not repeat each other.
4. **Copy.** English source strings in `features/aiadmin/constants`, Vietnamese in `adminCopy.ts`. Add a short note
   that prices for the cost estimate do not follow a model change.

## Design Constraints

- Follow `docs/CODING_STANDARDS_WEB.md`.
  - Use `@pte/ui` components (Combobox/Select, Badge, Button, DashboardPanel).
  - Keep components small, use English source copy, and put no logic in JSX.
- Do not open a browser; verify with tsc, eslint and vitest only (user preference).
- Keep the free-text value exactly as typed, trimmed. Client-side, check the same pattern as the server so errors show
  before save.

## Acceptance

- Changing the chat model and saving shows "Đã đổi" with the new value.
- "Dùng mặc định" returns to the env value.
- With the list unavailable, typing a model still saves.
- An invalid value (with a space) cannot be saved and shows the error.
- The test button shows ok or a failure without saving.

## Tests

- vitest for `useModelsEditing`: the change set, invalid values, clear to default.
- vitest for `_AiModelsPanel`: read-only rows, list-unavailable hint, test result rendering.

## Quality and Testing State

- Quality: not evaluated
- Testing: not started
