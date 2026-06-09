# Design Layer

Use `huashu-design` as the design advisor before producing `spetoppt-g1` fields.

## Design Pass

For every page, decide:

- narrative role
- visual intent
- content density
- style direction
- main visual hierarchy
- what to omit

## Anti-Slop Checks

Reject:

- decorative icons with no meaning
- unsupported statistics
- fake quotations
- generic title plus bullets when the narration calls for a stronger visual idea
- one-note palettes
- page content that cannot be traced to `audio_text`

## Renderer Independence

Do not ask the user to hand-write `page_type` as a design requirement. Choose renderer fields only after the design pass.

## User Checkpoint

Before generation, show the user a page plan summary with page count, page IDs, each page's narrative role, visual intent, and enough exact `audio_text` or source excerpt to verify traceability.
