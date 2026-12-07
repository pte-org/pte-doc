# Plan: AI providers, models and keys set by the admin

Status: ✅ Implemented, not committed or deployed (revision 3, 2026-11-30)
Date: 2026-11-29
Mode: Hard (cross-repo pte-api + pte-web; secrets at rest; runtime client rebuild; SSRF surface)
Source: [brainstorm.md](brainstorm.md)

## Overview

The admin configures every AI feature on the "Tổng quan" tab of `/admin/ai`: which provider answers, which model, and
which key. Each feature has one card that is read-only until "Chỉnh sửa". There is also one shared **"AI dự phòng"**
card and a "Nhà cung cấp" card. Keys are encrypted in the database. `.env` only seeds the first start. Changes apply
to the next call without a restart.

## Phases

| # | Phase | Repo | Status |
|---|---|---|---|
| 1 | [Provider registry, encrypted keys, env seed](phase-01-provider-registry.md) | pte-api | ✅ |
| 2 | [Admin API: providers, feature bindings, test, models](phase-02-admin-api.md) | pte-api | ✅ |
| 3 | [Runtime: every AI client reads its binding, with backup](phase-03-runtime-bindings.md) | pte-api | ✅ |
| 4 | [AI overview: feature cards and provider card](phase-04-overview-cards.md) | pte-web | ✅ |
| 5 | [Verification and deploy notes](phase-05-verification.md) | all | ✅ |

Phases 2 and 3 depend on 1. Phase 4 needs the DTOs of 2 and can start once they are fixed.

## Key decisions

- **Ownership:** a new Spring Modulith module `aiconfig`.
  - It owns the provider table, the bindings, encryption and the env seed.
  - Other modules see only a port in `shared/ai`: `AiConnections.resolve(AiFeature) -> AiBinding` (main connection
    and model, plus the shared backup when the feature can use it).
  - Why a new module: billing owns commercial settings and itembank owns generation; neither should hold credentials
    for chat and scoring.
- **Tables (V69):**
  - `ai_providers`: `public_id`, `name`, `kind` (`OPENAI_COMPATIBLE`, `AZURE_SPEECH`, `KOKORO`), `base_url`,
    `region`, `api_key_ciphertext`, `api_key_last4`, `version`, timestamps, `deleted`.
  - `ai_feature_bindings`, one row per slot: `feature`, `provider_id`, `model`, `version`. There are no per-feature
    backup columns.
  - Feature slots:
    - `GENERATION_GENERATOR`, `GENERATION_REVIEWER`, `GENERATION_PICTURE` (model only; the provider is the
      generator's);
    - `SPEECH_SYNTHESIS`;
    - `CHAT`;
    - `SCORING_TEXT`, `SCORING_AUDIO`;
    - `BACKUP_TEXT`, `BACKUP_PICTURE`: the shared backup.
- **One shared backup ("AI dự phòng")**, decided 2026-11-30.
  - **Main providers stay as today:** CLIProxyAPI for generation (Capstone when it is not set), and Capstone for chat
    and scoring.
  - The backup card holds one OpenAI-compatible provider with a text model (`BACKUP_TEXT`) and a picture model
    (`BACKUP_PICTURE`). The user will create a dedicated combo model for it later.
  - **Every OpenAI-compatible feature falls back to it, scoring included:**
    - question generation, review and picture;
    - chat;
    - content scoring;
    - practice speaking heard by the model.
  - There is no per-feature switch.
  - Azure Speech (pronunciation) and Kokoro (reading aloud) are other kinds of service, so they show
    "Không có dự phòng".
  - **Same-target guard:** when the backup's provider and model equal the feature's main ones, the fallback is
    skipped. Retrying the same target that just failed is useless.
    - Right after the seed, chat and scoring have main = backup = Capstone/`Capstone`, so their fallback is a no-op
      until the admin sets the new combo.
    - Generation keeps today's behaviour: CLIProxyAPI, then Capstone.
  - Fallback is tried on transient failures only: timeout, network, 429, 5xx and auth errors. It is never tried on a
    content block or a bad request.
  - A score produced by the backup records the backup's model in `ai_model`, so it stays traceable.
- **Scoring slots are independent:** `SCORING_TEXT` works without `SCORING_AUDIO`.
  - Content scoring (essays, summaries, the content of spoken answers) runs on Capstone even with no Azure provider.
  - Task types that need pronunciation report "chưa cấu hình" instead of blocking startup, which today requires the
    Azure key even for essays.
- **Practice speaking listener:** the choice of who hears practice recordings moves from `.env`
  (`SCORING_AI_PRACTICE_SPEECH_VENDOR`) to the AI chấm điểm card. The two options are "the scoring model" (default,
  with fallback) and "Azure".
- **Encryption:**
  - AES-256-GCM with a random IV per value. The master key comes from `.env` `AI_SECRETS_MASTER_KEY` (base64, 32
    bytes).
  - Without the master key, the app starts on the `.env` providers and the edit API answers
    `AI_SECRETS_NOT_CONFIGURED`.
- **Seed:** on startup, if `ai_providers` is empty, import the `.env` providers and bindings:
  - AI gateway → Capstone;
  - `QUESTION_GEN_PRIMARY_*` → CLIProxyAPI, as generation main;
  - the shared backup → Capstone, with `Capstone` and `ag/gemini-3.1-flash-image`;
  - Kokoro;
  - Azure Speech.

  It runs once and is idempotent through a unique provider name.
- **Picture model (Describe Image):** the slot `GENERATION_PICTURE` holds only a model. It uses the generator's
  provider and is shown as the row "Vẽ ảnh" in the AI sinh đề card. Its backup is `BACKUP_PICTURE`.
  - Today the Capstone picture model is hard-coded (`ag/gemini-3.1-flash-image`, `QuestionGenerationProperties`
    line 77, no `.env` variable), and only CLIProxyAPI has `QUESTION_GEN_PRIMARY_IMAGE_MODEL`.
  - The seed copies both, so the hard-coded value becomes visible and editable.
  - `QUESTION_GEN_PICTURE_ENABLED` (`.env`) becomes the platform setting `ai_picture_generation_enabled` on the
    Settings page, next to the other AI switches.
- **Chat daily limit:** becomes the platform setting `chat_daily_limit` (seeded from `CHAT_AI_DAILY_LIMIT`), read by
  `ChatQuotaService` per message.
- **On/off switches:** unchanged, on the Settings page.
- **Password re-entry and passing connection test** are required to save a new key or address. Model-only changes
  need neither.

## Facts found while planning

- **Clients today and what each must become:**
  - `NineRouterLlmGateway`: model read per call; URL and key fixed in its `RestClient` at startup.
  - `FallbackLlmGateway`: wraps primary and Capstone.
  - `KokoroSpeechClient`: URL and key from `.env`.
  - `OpenAiChatClient`: all fixed at construction.
  - `OpenAiCompatibleStructuredClient`: all fixed at construction.
  - `AzureSpeechRestClient`: region and key fixed at construction.
  - All of them become "resolve the binding per call, reuse a client cached by binding version".
- **Provenance:**
  - `GeneratedQuestionWriter` line 125 records `meta.model` from `.env`. It must record the model that answered.
  - `MediaRenderer` line 194 records `meta.imageModel` as the Capstone picture model even when CLIProxyAPI drew the
    picture. It must record the model that drew it.
  - Chat and scoring already take the served model from the response.
- **Status DTO:** `AiOverviewService.status()` builds `AiStatusResponse` from `.env`. Phase 2 replaces its provider
  part with the bindings.
- **Overview tabs:** `AiOverviewView.tsx` has the tabs `overview`, `generation` and `chat`. The overview tab renders
  `_AiStatusPanel` and `_AiLimitsPanel`; the limits panel already has the "Chỉnh sửa" pattern to copy.
- **Migration:** the latest on `quang/feat/maintain-v3` is V68 (AI_DISABLED fix from PR #133), so this is V69. Re-check before creating it.

## Risks

| Risk | Level | Mitigation |
|---|---|---|
| Master key lost or rotated: stored keys unreadable | HIGH | Startup check; `.env` providers keep working; UI says "nhập lại key"; rotation procedure in the phase 5 notes |
| SSRF through an admin-typed URL | HIGH | `https` only; refuse private, loopback and link-local after DNS resolution; `.env` host allowlist for internal hosts; no redirects |
| A wrong key or model takes a feature down | HIGH | Test before save; shared backup; the overview shows the last call's status per feature |
| Backup scores differ from main scores (another model) | MEDIUM | Accepted by the user (2026-11-30); `ai_model` records which model scored; host can re-score |
| Backup equals main, so it gives no protection until the combo exists | LOW | Same-target guard; the backup card warns "Dự phòng đang trùng với nhà cung cấp chính của: Chatbot, Chấm điểm" |
| Client cache serves the old key after a save | MEDIUM | Cache keyed by binding version; the save bumps the version in the same transaction |
| Key leaks in logs, errors or audit | HIGH | Never log or return the key; the audit records `api_key: changed`; tests grep the responses for the key |
| Scope (5 phases, two repos) | MEDIUM | Phases 1–3 ship behind the `.env` seed with no visible change; phase 4 turns on the UI |
| New Modulith module breaks `ModuleStructureTest` | MEDIUM | Expose only the API package; check the test in phase 1 (it already has two old violations) |
