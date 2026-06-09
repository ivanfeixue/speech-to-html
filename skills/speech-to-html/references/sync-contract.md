# Sync Contract

## Page-Level Sync

First release uses one audio segment per page.

Rules:

- `data-index` starts at 1.
- Every slide has `data-audio-text`.
- `data-audio-text` matches the source `audio_text`.
- Each page maps to exactly one audio file.
- Audio files are present and non-empty.
- `sync_config.json` and `timestamp_config.json` agree on page count, slide indices, audio file list, and duration fields.

## Playback Controls

Preserve the `spetoppt-g1` presentation controls:

- visible play/pause button
- toolbar auto-hide
- space key toggles play and pause
- wheel or equivalent page preview navigation
- keyboard previous/next navigation
- manual page changes update active audio
- if playing, switching page plays the new page audio
- if paused, switching page does not start playback
- audio end advances to the next page and plays it

## Browser Verification

Open the generated HTML and verify:

- no blank page
- toolbar appears and hides
- play button works
- space key works
- wheel or navigation controls switch pages
- audio changes on page switch
- audio end advances to the next page
