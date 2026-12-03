# Phase 4: read API and api-client types

Repo: pte-api, pte-web (packages/api-client) · Depends on: phases 1 and 3 · Status: ✅

## Goal

The editor gets everything it needs from one read: effective and Pearson texts, scale, whether the count is
editable, and the thresholds with their kind. Writing stays the existing raw-parameters request.

## Changes

- **`TraitDetailsResponse`** gains:
  - `pearsonLevels` (catalog texts) next to `levels` (effective);
  - `scaleEditable` (boolean) and `thresholdKind` (`AZURE_SCORE`, `SEQUENCE_PERCENT` or null);
  - `thresholds` (effective, levels 1..N) and `pearsonThresholds` (defaults).
- **Write:** `RubricWriteRequest` unchanged (raw parameters JSON); the frontend sends `levelTexts` and
  `levelThresholds` only for traits that differ from Pearson.
- **Diff and impact:** `RubricDiffResponse` lists text, count and threshold changes per trait; the activation impact
  preview (sample scores) keeps working with the new parameters.
- **api-client:** `RubricTraitDetailsResponse`, `RubricTaskParameters` (`levelTexts?`, `levelThresholds?`) and the
  diff types updated; request functions unchanged.

## Design constraints

- Additive response fields only; existing consumers (tenant-web score explanation, practice) unaffected.
- `ApiInventoryExportTest` and `RouteContractTest` stay green (no new route).

## Tests

- Mapper: effective vs Pearson texts, `scaleEditable` and `thresholdKind` per source.
- Controller: a write with edited texts and thresholds round-trips through read.
- api-client: types compile in vendor-web and tenant-web.

## Quality / testing state

- [x] Response fields
- [x] Diff entries
- [x] api-client types
