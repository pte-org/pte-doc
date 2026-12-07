# Phase 2: read and save each feature's backup

Repo: pte-api · Depends on: phase 1 · Status: ✅

## Goal

`AiConnections.resolve(feature)` returns the feature's own backup. The admin API saves it. The text, picture, chat
and scoring clients need no change, because they already fall back to `AiBinding.backup()`.

## Changes

- **Snapshot.**
  - `SnapshotLoader` and `SlotSpec` read `backup_provider_id` and `backup_model`.
  - `BindingAssembler` builds `AiBinding(primary, backup)` from the feature's own row instead of `backupSlot()`.
  - The same-target guard stays.
- **Kind rules,** in one place (`FeatureBindingService`, `AiConfigConstants` codes):
  - `SPEECH_SYNTHESIS`: backup kind must be `KOKORO`.
  - `SCORING_AUDIO`: backup kind must be `AZURE_SPEECH`.
  - `PRACTICE_SCORING_AUDIO`: main and backup may each be `AZURE_SPEECH` or `OPENAI_COMPATIBLE`. A model is
    required for `OPENAI_COMPATIBLE`.
  - Every other feature: `OPENAI_COMPATIBLE`.
  - A wrong kind is rejected with `AI_BACKUP_KIND_INVALID` (400).
- **API.**
  - `FeatureBindingRequest` gains `backupProviderId` and `backupModel`, both optional; null clears the backup.
  - `FeatureBindingResponse` gains `backupProviderId`, `backupProviderName` and `backupModel`. `backupState` keeps
    its meaning.
  - New `PUT /api/v1/ai/features/backup` with body `{providerId, model}`: "apply to every text feature" in one
    transaction and one revision bump.
  - Remove `PUT /features/backup-shared` (`BackupRequest`) and the `BACKUP_*` slots from the list.
- **Audit.** Each backup change is written like a main change (`AI_FEATURE_BINDING`, `UPDATED`), with the old and new
  backup in the summary.
- **Env seed.** `EnvAiDefaults` seeds the backup of each text feature from the env gateway, as the shared backup was
  seeded before.

## Design constraints

- `aiconfig` stays the only module that knows about backups. `shared/ai` keeps `AiBinding` as is.
- `FeatureBindingService` holds at most 5 public methods. Move the kind rules into a small `BackupRules` class if
  needed.
- No file over 300 lines; `internal/**` at most 15 classes per package (ratchet tests).

## Tests

- `BindingAssemblerTest`:
  - a feature's own backup is used;
  - the same-target guard drops it;
  - a feature without a backup has none.
- `FeatureBindingServiceTest`:
  - each kind rule, including the practice-speaking mix;
  - "apply to every text feature" touches only text features and bumps the revision once.
- Controller test for the new fields and the removed endpoint.

## Quality / testing state

- [x] Snapshot and assembler read per-feature backups
- [x] API and kind rules done
- [x] Tests green (`ApiInventoryExportTest` not regenerated)
