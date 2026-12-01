# Brainstorm: AI providers, models and keys set by the admin

Date: 2026-11-29 · Author: quang · Status: decided (revision 3, 2026-11-30) · Next: `/ck:plan`

## Request

A PLATFORM_ADMIN, who is not technical, configures every AI feature on the vendor-web "Tổng quan AI" page without
editing `.env` or restarting. They can change:

- the **provider** (which service answers);
- the **model**;
- the **API key**.

Each feature is a section of its own, and everything is shown and edited in place on the overview tab.

*Revision 1* limited step 1 to models only and left URL and key for later. The user replaced it: providers and keys are
in scope now.

## How the AI is wired today (2026-11-29)

| Feature | Provider today | Backup today | Read from |
|---|---|---|---|
| Question generation (generator, reviewer, picture) | CLIProxyAPI if `QUESTION_GEN_PRIMARY_BASE_URL` is set, else Capstone | **Yes**: Capstone, when CLIProxyAPI is set (`FallbackLlmGateway`) | `.env`, fixed at startup |
| Reading items aloud (Kokoro TTS) | Kokoro | No | `.env` |
| Student chatbot | Capstone (`OpenAiChatClient`) | No; the student is told the system is busy and the message is refunded | `.env` |
| Scoring: text (transcripts, essays, pictures) | Capstone (`OpenAiCompatibleStructuredClient`) | No; retries on the same provider, then `SCORING_FAILED` | `.env` |
| Scoring: audio | Azure Speech (region + key, no URL) | No | `.env` |

- Gemini was removed on 2026-11-29 (pte-api `777e25ac`, `5d780277`).
- Capstone is a single point of failure: it is the main provider of chat and text scoring, and the backup of
  generation.

## Decisions

1. **Where.**
   - The "Tổng quan" tab of `/admin/ai` becomes the configuration tab: one card per feature, and one card listing the
     providers.
   - Each card is read-only until "Chỉnh sửa", following the pattern of the limits panel. No new page.
2. **Sections**, named for a non-technical admin:
   - **AI sinh đề**: main provider; generator, reviewer and picture models (the picture uses the generator's provider).
     The limits panel stays here.
   - **AI đọc đề (giọng nói)**: the Kokoro provider and its voices.
   - **AI chatbot**: provider and model; **messages per student per day** (moves from `.env` to a platform
     setting).
   - **AI chấm điểm**: provider and model for text; Azure Speech for audio (optional); who hears practice speaking.
   - **AI dự phòng**: one shared backup provider with a text and a picture model.
   - **Nhà cung cấp**: the list of providers. Each has a name, a type, an address (or a region), and a key that can
     be written but is never shown back; it also shows which features use it. A provider can be added, edited and
     its connection tested.
3. **One shared backup**, revision 3, 2026-11-30.
   - Main providers stay as today; Capstone stays the main provider of chat and scoring.
   - Every OpenAI-compatible feature falls back to the shared backup on transient failures, **scoring included**
     (the user requires a fallback for scoring).
   - The user will create a dedicated combo model for the backup later. Until then the backup equals the main
     provider of chat and scoring, and the same-target guard skips that useless retry.
   - Azure Speech and Kokoro are other kinds of service and have no backup.
4. **On/off switches stay on the Settings page**, as they are.
5. **Keys.**
   - Encrypted at rest (AES-GCM) with one master key from `.env` (`AI_SECRETS_MASTER_KEY`).
   - Write-only: the UI shows only the last 4 characters.
   - Saving a new key or address requires a successful "Kiểm tra kết nối" and **re-entering the admin's password**.
     The password step is the recommended default; the user can drop it.
6. **`.env` becomes the seed.** On first start with an empty table, the current `.env` providers and models are
   imported. After that the database wins. A running VPS keeps working on deploy.
7. **No restart.** The clients read the connection from a versioned cache and rebuild when the admin saves.

## Guard rails

- **SSRF:** the server calls whatever address the admin types.
  - Only `https` is allowed, and private, loopback and link-local addresses are refused.
  - Hosts inside the Docker network (Kokoro) are allowed only through an `.env` allowlist
    (`AI_PROVIDER_HOST_ALLOWLIST`).
- **Type decides the fields:**
  - OpenAI-compatible: URL, key, model;
  - Azure Speech: region, key;
  - Kokoro: URL, optional key, no model.
- **Audit:** who changed which provider, model or key (key changes record "changed", never the value).
- **Provenance:** generated questions and scores keep recording the model that actually answered.
- **A provider in use cannot be deleted.** The UI names the features that use it.

## Out of scope

- Prompt editing (already its own page).
- Per-tenant providers.
- Automatic switching on cost.
- Moving the on/off switches.
