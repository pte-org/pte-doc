# Phase 1: Provider registry, encrypted keys, env seed

Repo: pte-api · Depends on: none · Status: ⬜

## Goal

Providers and feature bindings live in the database with encrypted keys, are seeded from `.env`, and any module can
resolve a feature's connection through `shared/ai` without seeing a key it does not use.

## Steps

1. **Migration `V69__ai_providers.sql`.** Re-check the number first.
   - Create `ai_providers` and `ai_feature_bindings` (columns in plan.md).
   - Add a unique `name` on live providers, a check that `kind` matches its fields (`AZURE_SPEECH` has a region and
     no URL), and FKs from the bindings to the providers.
   - Seed the platform setting `chat_daily_limit` with `20`.
   - Seed the platform setting `ai_practice_speech_listener` with `MODEL`.
   - Seed the platform setting `ai_picture_generation_enabled` with `false` (today's default of
     `QUESTION_GEN_PICTURE_ENABLED`).
2. **Module `aiconfig`.**
   - `domain` holds the entities `AiProvider` and `AiFeatureBinding` (Lombok getters/setters, `@Version`, no
     `@Data`).
   - `internal/repository` and `internal/service` hold the rest.
   - The public package holds only the `AiConnections` implementation.
3. **Shared port.**
   - `shared/ai/AiFeature` (the seven slots).
   - `AiConnection(kind, baseUrl, region, apiKey, model)`.
   - `AiBinding(primary, backup?, version)`: `backup` is the shared `BACKUP_TEXT` or `BACKUP_PICTURE` connection, present
     only for OpenAI-compatible slots and absent when it equals the main provider and model (same-target guard).
   - `AiConnections.resolve(AiFeature)`.
4. **Encryption.**
   - `SecretCipher`: AES-256-GCM with a 12-byte random IV, stored as `base64(iv | ciphertext)`.
   - The master key comes from `AI_SECRETS_MASTER_KEY` and is validated at startup (32 bytes after base64).
   - With no master key, only the seed providers read from `.env` are usable, and writes are refused.
5. **Seed.** `AiProviderSeeder` runs on `ApplicationReadyEvent` when the table is empty, in one transaction.
   - It imports the AI gateway, CLIProxyAPI (only if a base URL is set), Kokoro and Azure Speech.
   - It binds generation to CLIProxyAPI, or to Capstone when there is no CLIProxyAPI. Chat and scoring text go to
     Capstone, audio to Azure (only if its key is set), and speech to Kokoro.
   - It binds the shared backup to Capstone: `BACKUP_TEXT` = the `.env` gateway model, `BACKUP_PICTURE` =
     `ag/gemini-3.1-flash-image`.
   - It copies `SCORING_AI_PRACTICE_SPEECH_VENDOR` into the setting `ai_practice_speech_listener` (`MODEL` or
     `AZURE`).
   - It also copies the models from `.env`. The picture model of CLIProxyAPI is `QUESTION_GEN_PRIMARY_IMAGE_MODEL`;
     `BACKUP_PICTURE` takes the hard-coded `ag/gemini-3.1-flash-image` (no `.env` variable exists).
6. **Resolver cache.** `AiConnectionsService` caches the bindings in memory, keyed by a global config version.
   - A save bumps the version, and the next `resolve` reloads.
   - It also checks the version at most once per second, so a second app instance picks up changes as well.

## Design Constraints

- `docs/CODING_STANDARDS_API.md`:
  - constants in `AiConfigConstants`;
  - injected `Clock`;
  - ≤ 300 lines per file;
  - `internal/**` packages ≤ 15 classes;
  - one `@Autowired` constructor.
- `ModuleStructureTest`: no module reaches `aiconfig.internal`. Run it and compare against the two existing
  violations.
- Keys never appear in `toString`, logs, exceptions or DTOs. `AiConnection.toString()` masks the key.
- Never print `.env` values while testing the seed.

## Acceptance

- A fresh database plus the current `.env` gives four providers and seven bindings that match `.env`.
- Restarting does not seed again.
- The ciphertext in the DB does not contain the key, decrypting returns it, and a wrong master key fails clearly
  without leaking anything.
- With no `AI_SECRETS_MASTER_KEY`, the app starts and `resolve` still answers from `.env`.

## Tests

- `SecretCipherTest`: round trip, tamper detection, wrong key.
- `AiProviderSeederTest`: with and without CLIProxyAPI; runs only once.
- `AiConnectionsServiceTest`:
  - a version bump reloads;
  - the backup is attached only to OpenAI-compatible slots;
  - the backup is dropped when it equals the main provider and model.
- Postgres IT: migration, constraints, seed.

## Quality and Testing State

- Quality: [quality: skipped_by_user; decision: user_confirmed_skip]
- Testing: unit tests written and passing (aiconfig suite, 52 tests)
