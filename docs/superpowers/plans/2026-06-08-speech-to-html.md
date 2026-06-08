# Speech To HTML Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and install the first release of the `speech-to-html` Codex skill for turning spoken scripts into HTML presentation decks with Edge TTS and page-level sync.

**Architecture:** Create the skill source in this repository under `skills/speech-to-html`, then install the same folder to `C:\Users\admin\.codex\skills\speech-to-html`. Keep `speech-to-html` as an orchestration skill: upstream content/design contracts are renderer-neutral, while the first-release scripts validate and adapt to the installed `spetoppt-g1` renderer.

**Tech Stack:** Codex skill markdown, Python 3 standard library, existing `spetoppt-g1` Python scripts, existing `huashu-design` references, Git for versioning.

---

## File Structure

Create these source files in the repository:

- `skills/speech-to-html/SKILL.md`: concise trigger and workflow instructions.
- `skills/speech-to-html/agents/openai.yaml`: UI metadata for Codex skill discovery.
- `skills/speech-to-html/references/architecture.md`: layer responsibilities and provider boundaries.
- `skills/speech-to-html/references/mapping-contract.md`: renderer-neutral page record and adapter output rules.
- `skills/speech-to-html/references/design-layer.md`: how to use `huashu-design` as the design advisor.
- `skills/speech-to-html/references/sync-contract.md`: playback, navigation, and sync rules.
- `skills/speech-to-html/references/provider-roadmap.md`: first-release Edge TTS policy and future providers.
- `skills/speech-to-html/scripts/validate_mapping.py`: validates `speech-to-html` design records and first-release adapter mapping files.
- `skills/speech-to-html/scripts/validate_sync.py`: validates generated HTML, audio files, and sync config.
- `skills/speech-to-html/scripts/build_speech_deck.py`: CLI wrapper that calls installed `spetoppt-g1` generation from a mapping file.
- `tests/test_speech_to_html_validators.py`: unit tests for validation scripts.

Do not create an `assets/` folder unless a real asset is needed. Do not add placeholder asset files.

Install target after source validation:

- `C:\Users\admin\.codex\skills\speech-to-html`

## Task 1: Skill Skeleton And Metadata

**Files:**
- Create: `skills/speech-to-html/SKILL.md`
- Create: `skills/speech-to-html/agents/openai.yaml`
- Test: `C:\Users\admin\.codex\skills\.system\skill-creator\scripts\quick_validate.py`

- [ ] **Step 1: Write the failing validation command**

Run:

```powershell
& 'C:\Users\admin\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' `
  'C:\Users\admin\.codex\skills\.system\skill-creator\scripts\quick_validate.py' `
  'skills\speech-to-html'
```

Expected: FAIL with `SKILL.md not found`.

- [ ] **Step 2: Create `SKILL.md`**

Create `skills/speech-to-html/SKILL.md` with this content:

```markdown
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
```

- [ ] **Step 3: Create `agents/openai.yaml`**

Create `skills/speech-to-html/agents/openai.yaml` with this content:

```yaml
interface:
  display_name: "Speech To HTML"
  short_description: "Turn spoken scripts into synced HTML decks."
  default_prompt: "Use $speech-to-html to turn this spoken script into a synced HTML presentation deck."

policy:
  allow_implicit_invocation: true
```

- [ ] **Step 4: Run skill validation**

Run:

```powershell
& 'C:\Users\admin\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' `
  'C:\Users\admin\.codex\skills\.system\skill-creator\scripts\quick_validate.py' `
  'skills\speech-to-html'
```

Expected: PASS with `Skill is valid!`.

- [ ] **Step 5: Commit**

Run:

```powershell
& 'C:\Program Files\Git\cmd\git.exe' add skills/speech-to-html/SKILL.md skills/speech-to-html/agents/openai.yaml
& 'C:\Program Files\Git\cmd\git.exe' commit -m 'feat: scaffold speech-to-html skill'
```

Expected: commit succeeds.

## Task 2: Reference Documents

**Files:**
- Create: `skills/speech-to-html/references/architecture.md`
- Create: `skills/speech-to-html/references/mapping-contract.md`
- Create: `skills/speech-to-html/references/design-layer.md`
- Create: `skills/speech-to-html/references/sync-contract.md`
- Create: `skills/speech-to-html/references/provider-roadmap.md`

- [ ] **Step 1: Create `references/architecture.md`**

```markdown
# Architecture

`speech-to-html` has four layers.

## Content Layer

Input is either a full spoken script or an existing mapping file. Full scripts are split into page-level records. Every page record must preserve exact `audio_text`.

## Design Layer

Use `huashu-design` as the design advisor. Decide narrative role, visual intent, density, rhythm, and anti-slop constraints before choosing renderer-specific fields.

## Adapter Layer

Translate renderer-neutral page records into a renderer mapping. First release targets installed `spetoppt-g1`. Treat `page_type`, `section_tag`, and component fields as adapter output, not upstream source truth.

## Generation Layer

First release calls installed `spetoppt-g1` scripts to generate HTML, Edge TTS audio, `sync_config.json`, and `timestamp_config.json`.

## Provider Boundary

Future versions may replace the `spetoppt-g1` adapter with a `huashu-design` deck renderer. Keep source page records stable so only the adapter changes.
```

- [ ] **Step 2: Create `references/mapping-contract.md`**

````markdown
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

These fields are implementation details. User-provided `spetoppt-g1` mappings are accepted, but their renderer fields are hints.

## Traceability Rule

Every title, bullet, card, number, contrast, case, and visual claim must trace back to the page's `audio_text` or explicit user-provided source material.
````

- [ ] **Step 3: Create `references/design-layer.md`**

```markdown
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

Before generation, show the user a page plan summary with page count, each page's narrative role, visual intent, and audio_text summary.
```

- [ ] **Step 4: Create `references/sync-contract.md`**

```markdown
# Sync Contract

## Page-Level Sync

First release uses one audio segment per page.

Rules:

- `data-index` starts at 1.
- Every slide has `data-audio-text`.
- `data-audio-text` matches the source `audio_text`.
- Each page maps to exactly one audio file.
- `sync_config.json` and `timestamp_config.json` agree with generated pages.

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
```

- [ ] **Step 5: Create `references/provider-roadmap.md`**

```markdown
# Provider Roadmap

## First Release

Use Edge TTS by default. It is free, suitable for high-volume generation, and already supported by `spetoppt-g1`.

## Optional Future TTS Providers

Commercial providers such as Doubao may be added behind a provider interface. They must not block the Edge TTS path.

## Future Render Providers

First release render provider: `spetoppt-g1`.

Future render provider: `huashu-design` deck renderer. Keep upstream page records stable so renderer replacement does not change user input.
```

- [ ] **Step 6: Commit**

Run:

```powershell
& 'C:\Program Files\Git\cmd\git.exe' add skills/speech-to-html/references
& 'C:\Program Files\Git\cmd\git.exe' commit -m 'docs: add speech-to-html reference contracts'
```

Expected: commit succeeds.

## Task 3: Mapping Validator

**Files:**
- Create: `skills/speech-to-html/scripts/validate_mapping.py`
- Create: `tests/test_speech_to_html_validators.py`

- [ ] **Step 1: Write failing tests**

Create `tests/test_speech_to_html_validators.py` with this initial content:

```python
import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VALIDATE_MAPPING = ROOT / "skills" / "speech-to-html" / "scripts" / "validate_mapping.py"


def load_module(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_validate_design_records_requires_audio_text():
    module = load_module(VALIDATE_MAPPING)
    report = module.validate_design_records([
        {"page_id": 1, "audio_text": "第一页口播。", "content_atoms": {"headline": "第一页"}},
        {"page_id": 2, "content_atoms": {"headline": "缺音频"}},
    ])
    assert report["ok"] is False
    assert any("page 2" in error for error in report["errors"])


def test_validate_design_records_flags_untraceable_headline():
    module = load_module(VALIDATE_MAPPING)
    report = module.validate_design_records([
        {
            "page_id": 1,
            "audio_text": "保险配置要先看家庭责任。",
            "content_atoms": {"headline": "火星移民计划"},
        }
    ])
    assert report["ok"] is False
    assert any("not traceable" in error for error in report["errors"])


def test_validate_design_records_accepts_traceable_atoms():
    module = load_module(VALIDATE_MAPPING)
    report = module.validate_design_records([
        {
            "page_id": 1,
            "audio_text": "保险配置要先看家庭责任，再看预算。",
            "narrative_role": "core-claim",
            "visual_intent": "Show responsibility before budget.",
            "content_atoms": {
                "headline": "家庭责任",
                "key_points": ["预算"],
                "numbers": [],
                "contrasts": [],
                "cases": [],
            },
        }
    ])
    assert report["ok"] is True
    assert report["errors"] == []
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
& 'C:\Users\admin\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests/test_speech_to_html_validators.py -q
```

Expected: FAIL because `validate_mapping.py` does not exist.

- [ ] **Step 3: Implement `validate_mapping.py`**

Create `skills/speech-to-html/scripts/validate_mapping.py` with this content:

```python
#!/usr/bin/env python3
"""Validate speech-to-html page records and first-release mapping text."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def _flatten_atoms(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        result: list[str] = []
        for nested in value.values():
            result.extend(_flatten_atoms(nested))
        return result
    if isinstance(value, list):
        result: list[str] = []
        for nested in value:
            result.extend(_flatten_atoms(nested))
        return result
    return [str(value)]


def _traceable(atom: str, audio_text: str) -> bool:
    atom = atom.strip()
    if not atom:
        return True
    if atom in audio_text:
        return True
    compact_atom = "".join(atom.split())
    compact_audio = "".join(audio_text.split())
    if compact_atom and compact_atom in compact_audio:
        return True
    # Allow short extracted phrases when at least half their CJK chars appear.
    chars = [ch for ch in compact_atom if "\u4e00" <= ch <= "\u9fff"]
    if len(chars) >= 2:
        hits = sum(1 for ch in chars if ch in compact_audio)
        return hits / len(chars) >= 0.5
    return False


def validate_design_records(records: list[dict[str, Any]]) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    for index, record in enumerate(records, start=1):
        page_id = record.get("page_id", index)
        audio_text = str(record.get("audio_text", "")).strip()
        if not audio_text:
            errors.append(f"page {page_id}: missing audio_text")
            continue

        if not record.get("narrative_role"):
            warnings.append(f"page {page_id}: missing narrative_role")
        if not record.get("visual_intent"):
            warnings.append(f"page {page_id}: missing visual_intent")

        for atom in _flatten_atoms(record.get("content_atoms", {})):
            if not _traceable(atom, audio_text):
                errors.append(f"page {page_id}: content atom not traceable to audio_text: {atom}")

    return {"ok": not errors, "errors": errors, "warnings": warnings, "page_count": len(records)}


def load_records(path: Path) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict) and isinstance(data.get("pages"), list):
        return data["pages"]
    if isinstance(data, list):
        return data
    raise ValueError("Expected a JSON list or an object with a pages list.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate speech-to-html design records.")
    parser.add_argument("input", help="JSON file containing design records")
    parser.add_argument("--json", action="store_true", help="Print report as JSON")
    args = parser.parse_args()

    report = validate_design_records(load_records(Path(args.input)))
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for error in report["errors"]:
            print(f"ERROR: {error}")
        for warning in report["warnings"]:
            print(f"WARN: {warning}")
        print(f"pages: {report['page_count']}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 4: Run tests to verify they pass**

Run:

```powershell
& 'C:\Users\admin\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests/test_speech_to_html_validators.py -q
```

Expected: PASS with `3 passed`.

- [ ] **Step 5: Commit**

Run:

```powershell
& 'C:\Program Files\Git\cmd\git.exe' add skills/speech-to-html/scripts/validate_mapping.py tests/test_speech_to_html_validators.py
& 'C:\Program Files\Git\cmd\git.exe' commit -m 'feat: add speech mapping validator'
```

Expected: commit succeeds.

## Task 4: Sync Validator

**Files:**
- Modify: `tests/test_speech_to_html_validators.py`
- Create: `skills/speech-to-html/scripts/validate_sync.py`

- [ ] **Step 1: Add failing sync validator test**

Append this to `tests/test_speech_to_html_validators.py`:

```python

VALIDATE_SYNC = ROOT / "skills" / "speech-to-html" / "scripts" / "validate_sync.py"


def test_validate_sync_checks_html_audio_and_config(tmp_path):
    module = load_module(VALIDATE_SYNC)
    deck = tmp_path / "deck.html"
    audio_dir = tmp_path / "audio"
    audio_dir.mkdir()
    (audio_dir / "01.mp3").write_bytes(b"fake mp3 bytes")
    (audio_dir / "sync_config.json").write_text(
        '{"slides":[{"slide_index":1,"audio_file":"01.mp3","duration_seconds":1.2}],"slide_count":1}',
        encoding="utf-8",
    )
    (audio_dir / "timestamp_config.json").write_text(
        '{"slides":[{"slide_index":1,"audio_file":"01.mp3","duration_seconds":1.2}],"slide_count":1}',
        encoding="utf-8",
    )
    deck.write_text(
        '<div class="slide" data-index="1" data-audio-text="hello"></div>',
        encoding="utf-8",
    )

    report = module.validate_sync(deck, audio_dir, [{"page_id": 1, "audio_text": "hello"}])
    assert report["ok"] is True
    assert report["errors"] == []
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
& 'C:\Users\admin\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests/test_speech_to_html_validators.py -q
```

Expected: FAIL because `validate_sync.py` does not exist.

- [ ] **Step 3: Implement `validate_sync.py`**

Create `skills/speech-to-html/scripts/validate_sync.py` with this content:

```python
#!/usr/bin/env python3
"""Validate generated HTML/audio page-level sync."""

from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path
from typing import Any


SLIDE_RE = re.compile(
    r'<[^>]*class="[^"]*\bslide\b[^"]*"[^>]*data-index="(?P<index>\d+)"[^>]*data-audio-text="(?P<audio>[^"]*)"',
    re.IGNORECASE,
)


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _slides_from_config(config: dict[str, Any]) -> list[dict[str, Any]]:
    slides = config.get("slides", [])
    return slides if isinstance(slides, list) else []


def validate_sync(deck_path: Path, audio_dir: Path, records: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    if not deck_path.exists():
        errors.append(f"HTML not found: {deck_path}")
        return {"ok": False, "errors": errors, "warnings": warnings}
    if not audio_dir.exists():
        errors.append(f"audio directory not found: {audio_dir}")
        return {"ok": False, "errors": errors, "warnings": warnings}

    html_text = deck_path.read_text(encoding="utf-8", errors="replace")
    html_slides = [
        {"index": int(match.group("index")), "audio_text": html.unescape(match.group("audio"))}
        for match in SLIDE_RE.finditer(html_text)
    ]
    if not html_slides:
        errors.append("no slides with data-index and data-audio-text found")

    expected_indices = list(range(1, len(html_slides) + 1))
    actual_indices = [slide["index"] for slide in html_slides]
    if actual_indices != expected_indices:
        errors.append(f"data-index sequence mismatch: expected {expected_indices}, got {actual_indices}")

    if records is not None:
        if len(records) != len(html_slides):
            errors.append(f"record/page count mismatch: records={len(records)}, html_slides={len(html_slides)}")
        for record, slide in zip(records, html_slides):
            expected_audio = str(record.get("audio_text", "")).strip()
            if expected_audio and expected_audio != slide["audio_text"].strip():
                errors.append(f"page {slide['index']}: data-audio-text does not match source audio_text")

    sync_path = audio_dir / "sync_config.json"
    timestamp_path = audio_dir / "timestamp_config.json"
    if not sync_path.exists():
        errors.append("missing sync_config.json")
        sync = {"slides": []}
    else:
        sync = _read_json(sync_path)
    if not timestamp_path.exists():
        errors.append("missing timestamp_config.json")
        timestamp = {"slides": []}
    else:
        timestamp = _read_json(timestamp_path)

    sync_slides = _slides_from_config(sync)
    timestamp_slides = _slides_from_config(timestamp)
    if sync_slides and len(sync_slides) != len(html_slides):
        errors.append(f"sync slide count mismatch: sync={len(sync_slides)}, html={len(html_slides)}")
    if timestamp_slides and len(timestamp_slides) != len(html_slides):
        errors.append(f"timestamp slide count mismatch: timestamp={len(timestamp_slides)}, html={len(html_slides)}")

    for slide in sync_slides:
        audio_file = slide.get("audio_file") or slide.get("audio")
        if not audio_file:
            errors.append(f"sync slide {slide.get('slide_index')}: missing audio file")
            continue
        audio_path = audio_dir / str(audio_file)
        if not audio_path.exists():
            errors.append(f"audio file missing: {audio_file}")
        elif audio_path.stat().st_size <= 0:
            errors.append(f"audio file is empty: {audio_file}")

    return {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "html_slides": len(html_slides),
        "sync_slides": len(sync_slides),
        "timestamp_slides": len(timestamp_slides),
    }


def _load_records(path: Path | None) -> list[dict[str, Any]] | None:
    if path is None:
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict) and isinstance(data.get("pages"), list):
        return data["pages"]
    if isinstance(data, list):
        return data
    raise ValueError("Expected records JSON list or object with pages list.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate generated speech-to-html sync.")
    parser.add_argument("--html", required=True, help="Generated HTML deck path")
    parser.add_argument("--audio-dir", required=True, help="Generated audio directory")
    parser.add_argument("--records", help="Optional source records JSON")
    args = parser.parse_args()

    report = validate_sync(Path(args.html), Path(args.audio_dir), _load_records(Path(args.records)) if args.records else None)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 4: Run tests to verify they pass**

Run:

```powershell
& 'C:\Users\admin\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests/test_speech_to_html_validators.py -q
```

Expected: PASS with `4 passed`.

- [ ] **Step 5: Commit**

Run:

```powershell
& 'C:\Program Files\Git\cmd\git.exe' add skills/speech-to-html/scripts/validate_sync.py tests/test_speech_to_html_validators.py
& 'C:\Program Files\Git\cmd\git.exe' commit -m 'feat: add speech sync validator'
```

Expected: commit succeeds.

## Task 5: Build Wrapper

**Files:**
- Create: `skills/speech-to-html/scripts/build_speech_deck.py`

- [ ] **Step 1: Create wrapper script**

Create `skills/speech-to-html/scripts/build_speech_deck.py` with this content:

```python
#!/usr/bin/env python3
"""Build a speech-to-html deck through the installed spetoppt-g1 renderer."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


DEFAULT_SPETOPPT = Path.home() / ".codex" / "skills" / "spetoppt-g1" / "scripts"


def import_spetoppt(spetoppt_scripts: Path):
    if not (spetoppt_scripts / "generate_ppt.py").exists():
        raise FileNotFoundError(f"spetoppt-g1 generate_ppt.py not found in {spetoppt_scripts}")
    sys.path.insert(0, str(spetoppt_scripts))
    from generate_ppt import generate_all, parse_mapping  # type: ignore

    return parse_mapping, generate_all


def build(mapping: Path, output_dir: Path, title: str, style: str, voice: str, auto_audio: bool, spetoppt_scripts: Path) -> dict:
    parse_mapping, generate_all = import_spetoppt(spetoppt_scripts)
    mapping_text = mapping.read_text(encoding="utf-8")
    pages = parse_mapping(mapping_text)
    output_dir.mkdir(parents=True, exist_ok=True)
    result = generate_all(
        pages=pages,
        output_dir=str(output_dir),
        page_title=title,
        style=style,
        auto_audio=auto_audio,
        voice=voice,
    )
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Build an HTML deck from a confirmed speech-to-html mapping.")
    parser.add_argument("--mapping", required=True, help="Confirmed adapter mapping markdown file")
    parser.add_argument("--output-dir", required=True, help="Output directory")
    parser.add_argument("--title", default="Speech To HTML Deck")
    parser.add_argument("--style", default="magazine-pro")
    parser.add_argument("--voice", default="zh-CN-YunyangNeural")
    parser.add_argument("--no-audio", action="store_true")
    parser.add_argument("--spetoppt-scripts", default=str(DEFAULT_SPETOPPT))
    args = parser.parse_args()

    result = build(
        mapping=Path(args.mapping),
        output_dir=Path(args.output_dir),
        title=args.title,
        style=args.style,
        voice=args.voice,
        auto_audio=not args.no_audio,
        spetoppt_scripts=Path(args.spetoppt_scripts),
    )
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    errors = result.get("quality_errors") or []
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 2: Run help command**

Run:

```powershell
& 'C:\Users\admin\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' `
  'skills\speech-to-html\scripts\build_speech_deck.py' --help
```

Expected: exit 0 and usage text includes `--mapping`, `--output-dir`, and `--style`.

- [ ] **Step 3: Run unit tests again**

Run:

```powershell
& 'C:\Users\admin\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests/test_speech_to_html_validators.py -q
```

Expected: PASS with `4 passed`.

- [ ] **Step 4: Commit**

Run:

```powershell
& 'C:\Program Files\Git\cmd\git.exe' add skills/speech-to-html/scripts/build_speech_deck.py
& 'C:\Program Files\Git\cmd\git.exe' commit -m 'feat: add speech deck build wrapper'
```

Expected: commit succeeds.

## Task 6: Install And Validate Skill

**Files:**
- Copy source folder to: `C:\Users\admin\.codex\skills\speech-to-html`

- [ ] **Step 1: Confirm destination does not already exist**

Run:

```powershell
Test-Path -LiteralPath 'C:\Users\admin\.codex\skills\speech-to-html'
```

Expected: `False`. If `True`, inspect the directory before replacing it.

- [ ] **Step 2: Copy skill source to Codex skills directory**

Run:

```powershell
Copy-Item -LiteralPath 'skills\speech-to-html' -Destination 'C:\Users\admin\.codex\skills\speech-to-html' -Recurse
```

Expected: copy succeeds.

- [ ] **Step 3: Validate installed skill**

Run:

```powershell
& 'C:\Users\admin\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' `
  'C:\Users\admin\.codex\skills\.system\skill-creator\scripts\quick_validate.py' `
  'C:\Users\admin\.codex\skills\speech-to-html'
```

Expected: PASS with `Skill is valid!`.

- [ ] **Step 4: Verify installed scripts are callable**

Run:

```powershell
& 'C:\Users\admin\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' `
  'C:\Users\admin\.codex\skills\speech-to-html\scripts\build_speech_deck.py' --help
& 'C:\Users\admin\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' `
  'C:\Users\admin\.codex\skills\speech-to-html\scripts\validate_mapping.py' --help
& 'C:\Users\admin\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' `
  'C:\Users\admin\.codex\skills\speech-to-html\scripts\validate_sync.py' --help
```

Expected: all three commands exit 0 and print usage text.

- [ ] **Step 5: Commit and push**

Run:

```powershell
& 'C:\Program Files\Git\cmd\git.exe' status --short
& 'C:\Program Files\Git\cmd\git.exe' push
```

Expected: working tree clean before push or only intentionally uncommitted local files; push succeeds.

## Self-Review Checklist

- Spec coverage: first-release scope, layering, Edge TTS, page-level sync, huashu-design design layer, spetoppt-g1 adapter, playback toolbar, wheel navigation, space key, validation, and installation are each covered by tasks.
- Placeholder scan: no task uses placeholder tokens or open-ended implementation instructions.
- Type consistency: validators use `audio_text`, `content_atoms`, `sync_config.json`, `timestamp_config.json`, `data-index`, and `data-audio-text` consistently with the spec.
