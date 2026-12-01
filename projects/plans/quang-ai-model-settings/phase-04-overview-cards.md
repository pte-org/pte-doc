# Phase 4: AI overview: feature cards and provider card

Repo: pte-web (vendor-web, packages/api-client) · Depends on: phase 2 DTOs · Status: ⬜

## Goal

The "Tổng quan" tab of `/admin/ai` shows every AI feature and its providers. The admin edits them in place, the same
way the limits panel works today.

## Layout (tab "Tổng quan")

1. **AI sinh đề**: the current status panel, reworked.
   - Read mode shows three rows with their provider and model:
     - "Sinh câu hỏi";
     - "Đánh giá câu hỏi";
     - "Vẽ ảnh (Describe Image)". When pictures are off on the Settings page, this row says "Đang tắt".
   - Edit mode has a provider select and model comboboxes. The picture row has a model only and uses the generator's
     provider.
   - The limits panel stays below it, unchanged.
2. **AI đọc đề (giọng nói)**: the Kokoro provider and the voices in use.
3. **AI chatbot**: provider and model, and **tin nhắn mỗi học viên / ngày** (saved through the settings API).
4. **AI chấm điểm**:
   - Chấm bài viết và nội dung nói: provider and model.
   - Chấm phát âm: the Azure provider, or "Chưa cấu hình".
   - Nghe bài nói luyện tập: "Model chấm điểm" (default) or "Azure".
5. **AI dự phòng**: one provider, a text model and a picture model.
   - The card lists what falls back to it: sinh đề, vẽ ảnh, chatbot, chấm nội dung, nghe bài luyện tập.
   - It also lists what cannot: phát âm (Azure) and đọc đề (Kokoro).
   - It warns "Đang trùng với nhà cung cấp chính của: …" when the backup equals a feature's main target.
6. **Nhà cung cấp**: a table of name, type, address or region, key ("•••• 1a2b" or "Chưa có key"), and the features
   that use it.
   - "Thêm nhà cung cấp" and "Sửa" open a dialog. The fields depend on the type.
   - The key field is write-only.
   - "Kiểm tra kết nối" must pass before "Lưu" is enabled.
   - Saving asks for the password.

Every feature card shows a line "Dự phòng: <provider>" (or "Không có dự phòng") and a status dot from the last call:
- "Hoạt động";
- "Đã chuyển sang dự phòng lúc 10:32";
- "Lỗi lúc 10:32: sai key".

A non-technical admin sees what broke without reading logs.

## Steps

1. Add the api-client types and endpoints for providers, features, test and models, plus `chat_daily_limit`.
2. Add the hooks `useFeatureBindingEditing` (copy the `useLimitsEditing` pattern) and `useProviderForm` (kind → fields,
   test-before-save gate).
3. Components: `_FeatureCard` (shared shell with view and edit), the four feature cards, `_ProvidersCard` and
   `_ProviderDialog`.
4. Write the copy in English source with Vietnamese in `adminCopy.ts`. Use plain words: "Dịch vụ AI", "Dự phòng",
   "Khoá truy cập (API key)".
5. Remove the "API key được cấu hình ở biến môi trường…" note.

## Design Constraints

- Follow `docs/CODING_STANDARDS_WEB.md`: `@pte/ui` components, small files, no logic in JSX.
- Never put the key in React Query caches or logs. Clear the field after save.
- Do not open a browser. Check with tsc, eslint and vitest (user preference).

## Acceptance

- The admin can switch chat to another provider and model and save. The card shows the new values.
- A provider with a failing test cannot be saved, and the error is shown in words.
- The key never appears again after saving.
- Changing the chat daily limit shows the new value.

## Tests

vitest for the following:
- the editing hooks;
- kind-dependent fields;
- the test-before-save gate;
- the masked key display;
- read-only rendering of every card.

## Quality and Testing State

- Quality: [quality: skipped_by_user; decision: user_confirmed_skip]
- Testing: vitest written and passing (aiConfig.test.tsx, 7 tests); vendor-web 1024/1024
