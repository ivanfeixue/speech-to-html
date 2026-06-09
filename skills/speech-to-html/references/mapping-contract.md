# Mapping Contract

## Renderer-Neutral Page Record

The upstream page record is JSON-compatible:

```json
{
  "page_id": 1,
  "audio_text": "Exact narration for this page.",
  "narrative_role": "problem-setup",
  "visual_intent": "What the audience should understand visually.",
  "content_atoms": {
    "headline": "Headline derived from audio_text",
    "key_points": ["Point derived from audio_text"],
    "numbers": [],
    "contrasts": [],
    "cases": []
  },
  "design_direction": {
    "style": "magazine",
    "density": "medium",
    "notes": "Anti-slop and rhythm constraints."
  }
}
```

Only `audio_text` is mandatory in the upstream contract. Other fields should be generated or reviewed from the narration.

## First-Release Adapter Output

The `spetoppt-g1` adapter may output:

- `page_type`
- `section_tag`
- `page_title`
- `audio_text`
- `@component` blocks
- `cards`
- `compare_*`
- cover fields
- ending fields

These fields are implementation details. User-provided `spetoppt-g1` mappings are accepted, and valid renderer fields may be preserved, but they remain adapter hints subject to traceability and design review.

If the adapter cannot represent a design record exactly, it must choose a stable `spetoppt-g1` fallback and report the downgrade.

## Traceability Rule

Every title, bullet, card, number, contrast, case, and visual claim must trace back to the page's `audio_text` or explicit user-provided source material.
