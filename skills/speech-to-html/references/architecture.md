# Architecture

`speech-to-html` has four layers.

## Content Layer

Input is either a full spoken script or an existing mapping file. Full scripts are split into page-level records. Every page record must preserve exact `audio_text`.

## Design Layer

Use `huashu-design` as the design advisor. Decide narrative role, visual intent, density, rhythm, and anti-slop constraints before choosing renderer-specific fields.

## Adapter Layer

Translate renderer-neutral page records into a renderer mapping. First release targets installed `spetoppt-g1`. Treat `page_type`, `section_tag`, and component fields as adapter output, not upstream source truth.

If a design intention cannot be represented by `spetoppt-g1`, downgrade to the closest stable layout and record the downgrade in validation or build output.

## Generation Layer

First release calls installed `spetoppt-g1` scripts to generate HTML, Edge TTS audio, `sync_config.json`, and `timestamp_config.json`.

## Provider Boundary

Future versions may replace the `spetoppt-g1` adapter with a `huashu-design` deck renderer. Keep source page records stable so only the adapter changes.
