# Speech To HTML Design Spec

## Goal

Create a new Codex skill named `speech-to-html` that turns spoken scripts, narration scripts, or lecture drafts into a high-quality HTML presentation deck with Edge TTS audio and page-level audio/visual synchronization.

The skill is a layered fusion of `spetoppt-g1` and `huashu-design`. It should support a two-mode long-term architecture, but the first release only implements the HTML presentation deck mode.

## First Release Scope

The first release supports:

- Full script input: a complete spoken script is split into page-level design units.
- Mapping input: an existing page mapping can be validated and used directly.
- Page-level synchronization: each page has one audio segment, and playback advances page by page.
- Edge TTS as the default and recommended provider because it is free and suitable for high-volume generation.
- `huashu-design` as the upstream design layer for visual direction, narrative structure, anti-slop review, page rhythm, and design quality checks.
- `spetoppt-g1` as the first rendering adapter for mapping-table parsing, HTML deck generation, Edge TTS generation, and existing playback controls.

The first release does not support:

- Continuous narration animation mode.
- In-page cue or keyword synchronization.
- MP4 export.
- Mandatory commercial TTS providers.
- Treating `spetoppt-g1` fields such as `page_type` as required upstream user-facing design fields.

## Architecture

`speech-to-html` is an orchestration skill with four layers.

### Content Layer

The content layer turns a full spoken script into page-level design records. Each record must preserve the exact page narration in `audio_text`.

The only mandatory upstream field is `audio_text`. Other design fields are generated from it and must be traceable to it:

- `narrative_role`: the role of this page in the story, such as problem setup, core claim, comparison, case, proof, or conclusion.
- `visual_intent`: what the audience should understand visually on this page.
- `content_atoms`: titles, claims, numbers, contrasts, cases, and key phrases extracted from `audio_text`.
- `design_direction`: visual density, rhythm, style, and anti-slop constraints selected with `huashu-design` guidance.

The content layer must not invent statistics, quotations, facts, brands, products, or claims that are absent from the source script unless the user explicitly provides or approves them.

### Design Layer

The design layer uses `huashu-design` as the design advisor. It decides how each page should feel and function before any renderer-specific field is chosen.

Responsibilities:

- Pick or propose a visual direction when the user has not specified one.
- Apply anti AI slop rules.
- Avoid generic template filling.
- Decide page density, hierarchy, typography direction, and visual rhythm.
- Ensure each page's visual content is derived from its `audio_text`.
- Review the generated design before it is adapted into renderer-specific fields.

The design layer should not require users to hand-write `page_type`, `section_tag`, component field names, or `spetoppt-g1` component syntax.

### Adapter Layer

The adapter layer translates the design records into the current renderer's required mapping format.

For the first release, the adapter targets `spetoppt-g1` and generates compatible fields such as:

- `page_type`
- `section_tag`
- `page_title`
- `audio_text`
- `@component` blocks
- `cards`
- `compare_*`
- ending page fields

These fields are implementation details. They are allowed in user-provided mapping files, but they are not the core upstream contract of `speech-to-html`.

If a design cannot be represented by the first-release `spetoppt-g1` adapter, the adapter should downgrade to a stable page structure and record the downgrade in the validation report.

### Generation Layer

The first release reuses `spetoppt-g1` generation capability:

- Parse mapping data.
- Generate HTML deck.
- Generate Edge TTS audio per page.
- Generate `sync_config.json`.
- Generate `timestamp_config.json`.
- Preserve playback controls and keyboard navigation.

The generation layer should be replaceable later through a `render_provider` concept, so a future version can use a `huashu-design` deck renderer without changing the upstream design contract.

## Data Flow

### Full Script Input

1. Read the complete spoken script.
2. Split it into semantic page segments.
3. Create design records with `audio_text`, `narrative_role`, `visual_intent`, `content_atoms`, and `design_direction`.
4. Present the page plan to the user for confirmation.
5. Convert confirmed design records into the `spetoppt-g1` mapping format.
6. Generate HTML, audio files, and synchronization config.
7. Verify output in files and browser playback.

### Mapping Input

1. Read the user-provided mapping.
2. Validate required narration and page correspondence.
3. Treat renderer-specific fields as hints, not design truth.
4. Apply design-layer review where possible.
5. Generate HTML, audio files, and synchronization config.
6. Verify output in files and browser playback.

## Page Splitting Principles

Page splitting should follow semantic transitions, not fixed character counts.

Each page should usually contain 15-45 seconds of narration. Shorter or longer pages are acceptable when the script structure calls for it, but the split must preserve meaning and pacing.

Each page must have:

- One non-empty `audio_text`.
- Visual content derived from that `audio_text`.
- A clear narrative role.
- A page-level design intention.

Each page should avoid:

- Decorative icons that do not add meaning.
- Fake data or unsupported statistics.
- Quotes not present in the source.
- Overly generic title plus bullet layouts when the narration calls for a stronger visual treatment.

## Mapping Contract

The upstream `speech-to-html` design contract is renderer-neutral. Its core page record is:

```json
{
  "page_id": 1,
  "audio_text": "The exact narration for this page.",
  "narrative_role": "problem-setup",
  "visual_intent": "Show the user's misconception and the tension behind it.",
  "content_atoms": {
    "headline": "A concise title derived from the narration",
    "key_points": ["Point from narration", "Point from narration"],
    "numbers": [],
    "contrasts": [],
    "cases": []
  },
  "design_direction": {
    "style": "magazine / swiss / custom direction",
    "density": "low / medium / high",
    "notes": "Design constraints and anti-slop reminders."
  }
}
```

The first-release adapter converts this into `spetoppt-g1` mapping syntax. Existing `spetoppt-g1` mapping files remain acceptable input, but the skill should distinguish between source design records and renderer adapter output.

## Playback And Navigation Contract

The first release must preserve the `spetoppt-g1` presentation control experience.

Required controls:

- Visible play/pause button for starting and pausing the current page audio.
- Toolbar auto-hide so controls do not obscure the presentation.
- Space key toggles play and pause.
- Mouse wheel or equivalent navigation switches page previews.
- Keyboard navigation supports previous and next page.
- Manual page changes update the active page and active audio.
- If audio is playing and the user switches page, the new page's audio should play instead of continuing the previous page's audio.
- If audio is paused and the user switches page, the deck should switch page without unexpectedly starting playback.
- When the current page audio ends, the deck should advance to the next page and play the next page's audio.

Required synchronization attributes:

- `data-index` starts at 1 and matches the page order.
- `data-audio-text` is present on every generated slide.
- `data-audio-text` matches the source page `audio_text`.
- Each generated audio file maps to exactly one page.
- `sync_config.json` and `timestamp_config.json` agree with the page count, audio file list, and measured durations.

## TTS Provider Policy

The first release defaults to Edge TTS because it is free, practical, and suitable for unlimited or high-volume spoken-script generation.

The skill may define a provider abstraction, but only Edge TTS is required for first-release success. Commercial providers such as Doubao should remain optional extensions and must not block the main workflow.

## Error Handling

If the script is too long for one deck, split it into multiple decks rather than creating an unwieldy file.

If a page has no `audio_text`, block generation and ask for correction.

If visual content cannot be traced to `audio_text`, flag the page before generation and remove or rewrite the unsupported content.

If Edge TTS fails, preserve the generated HTML and audio script, report that audio generation did not complete, and do not claim a finished synchronized deck.

If the design layer produces a page idea that the first-release `spetoppt-g1` adapter cannot render, downgrade to the closest stable layout and record the downgrade.

If a user provides an old `spetoppt-g1` mapping table, accept it as input but treat `page_type` and component fields as renderer hints.

## Verification

Verification must run before claiming completion.

Content checks:

- Every page has non-empty `audio_text`.
- Visual title and content are traceable to the page's `audio_text`.
- No unsupported fake facts, statistics, quotes, or brand claims appear.

Adapter checks:

- Generated mapping can be parsed by the `spetoppt-g1` adapter.
- Adapter downgrades are reported.
- Required ending and cover fields are present or safely generated.

Generation checks:

- HTML file exists.
- Audio directory exists when audio is requested.
- Audio file count matches the expected page count.
- Each audio file has non-zero size.
- `sync_config.json` exists and has the expected page count.
- `timestamp_config.json` exists and has the expected page count.

Browser checks:

- HTML opens without a blank page.
- Toolbar is visible when needed and auto-hides during presentation.
- Play button starts and pauses audio.
- Space key starts and pauses audio.
- Wheel or navigation controls switch pages.
- Manual page switching updates audio behavior according to play/pause state.
- Audio ending advances to the next page.
- `data-index` and `data-audio-text` match source data.

## Skill Directory Plan

The new skill should be created at:

```text
C:\Users\admin\.codex\skills\speech-to-html
```

Recommended structure:

```text
speech-to-html/
  SKILL.md
  agents/
    openai.yaml
  references/
    architecture.md
    mapping-contract.md
    design-layer.md
    sync-contract.md
    provider-roadmap.md
  scripts/
    build_speech_deck.py
    validate_mapping.py
    validate_sync.py
  assets/
    README-placeholder.txt
```

`SKILL.md` should stay concise and route the agent to reference files only when needed. It should not copy the full `spetoppt-g1` or `huashu-design` manuals.

## Roadmap

Phase 1: Implement the first-release HTML deck mode with Edge TTS, page-level synchronization, design-layer review, and preserved presentation controls.

Phase 2: Improve the `spetoppt-g1` adapter so more `huashu-design` page intentions can be represented cleanly.

Phase 3: Add a `huashu-design` deck renderer provider and reduce dependency on `spetoppt-g1` templates.

Phase 4: Add optional continuous narration animation mode.

Phase 5: Add optional MP4 export, BGM, SFX, and commercial TTS providers.

## Open Constraints

The current workspace is not a Git repository, so this design document cannot be committed here. The implementation can still create the new skill in the local Codex skills directory after the user approves this spec.
