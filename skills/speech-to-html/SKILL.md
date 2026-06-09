---
name: speech-to-html
description: Use when turning spoken scripts, narration drafts, lecture scripts, or page mappings into HTML presentation decks with Edge TTS audio, page-level audio/visual synchronization, playback controls, and huashu-design-guided visual planning.
---

# Speech To HTML

## Purpose

Turn a spoken script into a high-quality HTML presentation deck with page-level narration audio. Use `huashu-design` for upstream design judgment and `spetoppt-g1` as the first-release renderer adapter.

## Required Workflow

1. Identify input mode:
   - Full script: split into page-level design records.
   - Existing mapping: validate it before generation.
2. Preserve exact `audio_text` for every page.
3. Use `huashu-design` design principles before choosing renderer fields.
4. Present the page plan or mapping summary to the user before generation.
5. Adapt confirmed records to `spetoppt-g1` mapping syntax.
6. Generate HTML, Edge TTS audio, `sync_config.json`, and `timestamp_config.json`.
7. Verify playback and sync before claiming completion.

## Hard Rules

- `audio_text` is the only mandatory upstream page field.
- `page_type`, `section_tag`, and component fields are renderer details, not required design inputs.
- Page visuals must be traceable to that page's `audio_text`.
- Do not invent unsupported facts, statistics, quotes, products, or brand claims.
- Preserve the `spetoppt-g1` play button, toolbar auto-hide, wheel/page navigation, keyboard navigation, and space-key play/pause behavior.
- Default to Edge TTS because it is free and suitable for high-volume generation.

## Reference Routing

- Read `references/architecture.md` before creating or modifying the skill pipeline.
- Read `references/mapping-contract.md` before writing page records or adapter mapping.
- Read `references/design-layer.md` before planning visual direction.
- Read `references/sync-contract.md` before validating generated HTML/audio sync.
- Read `references/provider-roadmap.md` before changing TTS or renderer providers.

## Scripts

- `scripts/validate_mapping.py`: validate source design records or first-release mapping files.
- `scripts/build_speech_deck.py`: generate a deck from a confirmed mapping file via installed `spetoppt-g1`.
- `scripts/validate_sync.py`: validate generated HTML, audio files, and sync config.
