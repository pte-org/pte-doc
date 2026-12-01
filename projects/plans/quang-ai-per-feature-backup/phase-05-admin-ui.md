# Phase 5: admin UI, a backup section per feature, no Backup tab

Repo: pte-web (vendor-web, api-client) · Depends on: phase 2 and 4 DTOs · Status: ✅

## Goal

Each row of "Cấu hình tính năng" shows and edits its own backup. An admin who wants one backup for everything sets
it once with "Áp dụng cho mọi tính năng văn bản".

## Changes

- **api-client.**
  - `AiFeatureBindingResponse` gains `backupProviderId`, `backupProviderName` and `backupModel`.
  - `bindAiFeature` sends the backup.
  - New `applyAiBackupToText`.
  - `AiProviderTestRequest.audio`.
  - Remove the shared-backup request and type.
- **Edit panel** (`_AiEditDrawer`): the read-only "Cấu hình dự phòng" becomes an editable section, the same
  component as the main one (`AiSlotField`):
  - It lists only providers of the allowed kind. For practice speaking it lists Azure and OpenAI-compatible
    providers.
  - It has a model field for OpenAI-compatible providers and a "Không dùng dự phòng" option.
  - Its test button depends on the slot: "Kiểm tra kết nối" for text, "Thử vẽ ảnh" for pictures, "Thử nghe audio"
    for practice speaking with a model.
  - "Áp dụng dự phòng này cho mọi tính năng văn bản" is shown on text features. It asks for confirmation, listing the
    features it overwrites.
- **Picture row:** its backup has its own provider now. Drop the "Vẽ bằng nhà cung cấp dự phòng ở trên" wording.
- **Practice speaking row:**
  - It becomes a normal feature row: provider (Azure or a model) and backup.
  - The `practiceSpeech` extra and the setting toggle are removed.
- **Table.**
  - The "Dự phòng" column reads the feature's own backup.
  - Kokoro and exam Azure now show their backup or "Chưa cài" instead of "—".
- **Remove** the Backup tab (`_AiBackupTab`), `BACKUP_TARGET` and the shared-backup copy keys.
- **Health and summary.** `FALLBACK_USED` and the `NO_BACKUP` badge already work per feature. Check that Kokoro and
  Azure rows now show them.

## Design constraints

- Reuse `AiSlotField`, `ModelInput`, `AiPictureTest`, `Select`, `Drawer` and `ConfirmDialog`. No new visual
  components.
- Copy lives in `aiConfigCopy.ts` (EN and VI). Error codes such as `AI_BACKUP_KIND_INVALID` are mapped to readable
  text.
- Components stay under 150 lines and files under 300.

## Tests

- `useCardDraft`: the backup draft is dirty, valid and part of the save plan.
- The kind filter per feature, including the practice-speaking mix.
- The table "Dự phòng" column for a text, picture, Kokoro, Azure and practice-speaking row.
- "Apply to every text feature" calls the API once and does not touch Kokoro, Azure or practice speaking.

## Quality / testing state

- [x] Backup section in the edit panel
- [x] Practice speaking row reworked
- [x] Backup tab removed
- [x] tsc, eslint and vitest green
