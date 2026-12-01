# Plan: a backup of its own for every AI feature

Status: ✅ Implemented (manual check pending) — report pte-doc/plans/reports/261201-ai-per-feature-backup-verification.md
Date: 2026-12-01
Mode: Hard (cross-repo pte-api + pte-web; schema change; runtime fallback in three clients; scoring routes)
Follows: [quang-ai-model-settings](../quang-ai-model-settings/plan.md) (one shared backup, V69)

## Overview

Today every OpenAI-compatible feature falls back to one shared backup (`BACKUP_TEXT`, `BACKUP_PICTURE`), and Kokoro
and Azure have no backup at all. The admin wants a backup chosen per feature, so that other accounts can be used
where they matter:

- a second Kokoro server for reading aloud;
- a second Azure account or region for exam pronunciation;
- a cheaper or stronger model per job (exam scoring, practice scoring, chat, generation).

Practice speaking is loosened further: its main provider **and** its backup may each be either Azure Speech or any
model that can hear audio.

## Phases

| # | Phase | Repo | Status |
|---|---|---|---|
| 1 | [Schema: backup columns per feature, copy the shared backup](phase-01-schema.md) | pte-api | ✅ |
| 2 | [Bindings and API: read and save each feature's backup](phase-02-bindings-api.md) | pte-api | ✅ |
| 3 | [Kokoro and exam Azure: fall back to a backup of the same kind](phase-03-speech-backups.md) | pte-api | ✅ |
| 4 | [Practice speaking: Azure or an audio model, main and backup](phase-04-practice-speaking.md) | pte-api | ✅ |
| 5 | [Admin UI: backup section per feature, drop the Backup tab](phase-05-admin-ui.md) | pte-web | ✅ |
| 6 | [Verification and docs](phase-06-verification.md) | all | 🟡 |

Phase 2 depends on 1. Phases 3 and 4 depend on 2 and are independent of each other. Phase 5 needs the API shape of
phases 2 and 4 and can start once those DTOs are fixed.

## Key decisions

- **Storage.** `ai_feature_bindings` gets `backup_provider_id` and `backup_model` (V70).
  - The shared rows `BACKUP_TEXT` and `BACKUP_PICTURE` are copied into every feature that used them, then deleted.
  - The enum values stay readable for one release, so an older instance does not fail on a row it does not know.
- **Same kind for exam speech.**
  - Kokoro backs up only with Kokoro: voice names such as `af_heart` exist only there.
  - Exam pronunciation (`SCORING_AUDIO`) backs up only with Azure Speech, so exam scores stay on one kind of
    measurement.
- **Practice speaking is free.**
  - A new feature `PRACTICE_SCORING_AUDIO` takes either an `AZURE_SPEECH` provider or an `OPENAI_COMPATIBLE` provider
    and model that can hear audio. Its backup may be either kind too.
  - It replaces the `ai_practice_speech_azure` setting. The current setting value decides the initial binding, so
    nothing changes for the user on upgrade.
  - Not set means today's behaviour: the practice content-scoring model hears the speech.
- **Text and picture backups are any OpenAI-compatible provider.** The picture backup is now a full slot with its own
  provider, not a model of the text backup's provider.
- **One place to configure.**
  - The Backup tab is removed.
  - Each feature's edit panel has a backup section.
  - "Apply this backup to every text feature" fills the backup of all OpenAI-compatible text features in one save,
    so a single shared backup stays one click away.
- **"Try listening".** A probe sends a short WAV with a known sentence and passes only when the model's transcript
  contains it. This works like "Try drawing" for pictures. Without it, the admin cannot tell a model that hears
  audio from one that only reads text.
- **The same-target guard stays.** A backup equal to the main provider and model is ignored, and the row shows
  "Chưa có dự phòng".

## Out of scope

- More than one backup per feature (a chain). A 9router combo already chains text models.
- Mapping Kokoro voices onto another TTS service.
- Comparing or calibrating scores from Azure against scores from an audio model. Practice results already store the
  scorer (`audio+<model>`); showing it to the learner is a separate change.

## Risks

- **Scores of one practice item may come from different scorers.** The cause is a fallback between Azure and a
  model. This is accepted for practice; exam scoring stays Azure only.
- **Audio models differ in the input they accept.** The structured client already sends WAV; phase 4 records which
  providers pass "Try listening" and keeps the failure code readable.
- **Local profile `local-schema` skips Flyway.** V70 must be applied by hand to the local database (see phase 6).
