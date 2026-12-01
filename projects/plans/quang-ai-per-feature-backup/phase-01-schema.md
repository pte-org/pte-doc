# Phase 1: backup columns per feature, copy the shared backup

Repo: pte-api · Depends on: nothing · Status: ✅

## Goal

Every feature binding can hold its own backup, and no admin loses the backup configured today.

## Changes

- `V70__ai_feature_backups.sql`:
  - Add the columns:
    - `backup_provider_id bigint REFERENCES ai_providers (id)`;
    - `backup_model character varying(100)`.
  - Add `PRACTICE_SCORING_AUDIO` to `ck_ai_feature_bindings_feature`.
  - Copy the shared backup:
    - `BACKUP_TEXT` (provider and model) goes into `GENERATION_GENERATOR`, `GENERATION_REVIEWER`, `CHAT`,
      `SCORING_TEXT` and `PRACTICE_SCORING_TEXT`.
    - `BACKUP_PICTURE` goes into `GENERATION_PICTURE`, with the provider taken from `BACKUP_TEXT`, since that is how
      it draws today.
    - A feature with no row yet gets one, with a null main provider, so its backup is not lost.
  - Seed `PRACTICE_SCORING_AUDIO` from `ai_practice_speech_azure`:
    - `true`: bind the Azure provider that `SCORING_AUDIO` uses.
    - `false`: leave it unset (the practice content-scoring model hears the speech).
  - Delete the `BACKUP_TEXT` and `BACKUP_PICTURE` rows.
  - Keep both values in the check constraint for one release.
- `AiFeatureBinding` entity: add `backupProvider` (`@ManyToOne`, lazy) and `backupModel`.
- `AiFeature`:
  - add `PRACTICE_SCORING_AUDIO`;
  - mark `BACKUP_TEXT` and `BACKUP_PICTURE` deprecated (read-only, never offered);
  - `backupSlot()` is removed in phase 2.

## Design constraints

- Additive and idempotent. Running V70 on a database where no backup was set copies nothing.
- The migration runs before any code that reads the new columns. `ddl-auto: validate` must still pass on the old
  code, so the new columns are nullable.

## Tests

- A migration test on the throwaway Postgres DB:
  - after V70, each text feature carries the old shared backup;
  - the picture feature carries the picture backup;
  - the `BACKUP_*` rows are gone;
  - `PRACTICE_SCORING_AUDIO` follows the setting.
- `ddl-auto: validate` passes (app context test).

## Quality / testing state

- [x] V70 written and applied on the test DB
- [x] Entity and enum updated
- [ ] Migration test green (no Flyway migration test; V70 applied by hand on the local DB, see report)
