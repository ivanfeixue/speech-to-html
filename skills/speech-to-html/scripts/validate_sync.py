#!/usr/bin/env python3
"""Validate page-level synchronization between HTML slides and audio configs."""

from __future__ import annotations

import argparse
import html
import json
import sys
from html.parser import HTMLParser
from pathlib import Path
from typing import Any


class SlideParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.slides: list[dict[str, Any]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {name.lower(): value for name, value in attrs}
        classes = set((attr_map.get("class") or "").split())

        if "slide" not in classes:
            return
        if "data-index" not in attr_map or "data-audio-text" not in attr_map:
            return

        raw_index = attr_map.get("data-index") or ""
        try:
            slide_index: int | str = int(raw_index)
        except ValueError:
            slide_index = raw_index

        self.slides.append(
            {
                "slide_index": slide_index,
                "audio_text": html.unescape(attr_map.get("data-audio-text") or ""),
            }
        )


def _empty_result() -> dict[str, Any]:
    return {
        "ok": False,
        "errors": [],
        "warnings": [],
        "html_slides": [],
        "sync_slides": [],
        "timestamp_slides": [],
    }


def _read_json_config(path: Path, errors: list[str]) -> dict[str, Any] | None:
    if not path.exists():
        errors.append(f"missing config: {path.name}")
        return None

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"{path.name}: invalid JSON: {exc}")
        return None

    if not isinstance(data, dict):
        errors.append(f"{path.name}: config must be a JSON object")
        return None

    slides = data.get("slides")
    if not isinstance(slides, list):
        errors.append(f"{path.name}: slides must be a list")

    return data


def _audio_file(slide: dict[str, Any]) -> Any:
    return slide.get("audio_file") or slide.get("audio")


def _duration(slide: dict[str, Any]) -> Any:
    return slide.get("duration_seconds", slide.get("duration"))


def _compare_config_counts(
    name: str,
    config: dict[str, Any] | None,
    html_count: int,
    errors: list[str],
) -> list[dict[str, Any]]:
    if not config:
        return []

    slides = config.get("slides")
    if not isinstance(slides, list):
        return []

    slide_count = config.get("slide_count")
    if slide_count is not None and slide_count != html_count:
        errors.append(
            f"{name}: slide_count {slide_count} does not match HTML slide count {html_count}"
        )

    if len(slides) != html_count:
        errors.append(
            f"{name}: slides length {len(slides)} does not match HTML slide count {html_count}"
        )

    return slides


def _validate_html_slides(slides: list[dict[str, Any]], errors: list[str]) -> None:
    if not slides:
        errors.append("HTML contains no slides with class slide, data-index, and data-audio-text")
        return

    for expected_index, slide in enumerate(slides, start=1):
        if slide["slide_index"] != expected_index:
            errors.append(
                f"HTML slide {expected_index}: data-index must be {expected_index}, got {slide['slide_index']}"
            )


def _validate_records(
    records: list[dict[str, Any]] | None,
    html_slides: list[dict[str, Any]],
    errors: list[str],
) -> None:
    if records is None:
        return

    if len(records) != len(html_slides):
        errors.append(
            f"records length {len(records)} does not match HTML slide count {len(html_slides)}"
        )

    for index, (record, slide) in enumerate(zip(records, html_slides), start=1):
        record_text = str(record.get("audio_text") or "").strip()
        slide_text = str(slide.get("audio_text") or "").strip()
        if record_text != slide_text:
            page_id = record.get("page_id", index)
            errors.append(
                f"page {page_id}: record audio_text does not match HTML data-audio-text"
            )


def _validate_config_alignment(
    sync_slides: list[dict[str, Any]],
    timestamp_slides: list[dict[str, Any]],
    errors: list[str],
) -> None:
    if not sync_slides or not timestamp_slides:
        return

    sync_indexes = [slide.get("slide_index") for slide in sync_slides]
    timestamp_indexes = [slide.get("slide_index") for slide in timestamp_slides]
    if sync_indexes != timestamp_indexes:
        errors.append("sync_config and timestamp_config slide_index lists do not match")

    sync_audio = [_audio_file(slide) for slide in sync_slides]
    timestamp_audio = [_audio_file(slide) for slide in timestamp_slides]
    if sync_audio != timestamp_audio:
        errors.append("sync_config and timestamp_config audio file lists do not match")

    sync_duration = [_duration(slide) for slide in sync_slides]
    timestamp_duration = [_duration(slide) for slide in timestamp_slides]
    if sync_duration != timestamp_duration:
        errors.append("sync_config and timestamp_config duration lists do not match")


def _validate_audio_files(
    audio_dir: Path,
    sync_slides: list[dict[str, Any]],
    errors: list[str],
) -> None:
    for index, slide in enumerate(sync_slides, start=1):
        audio_file = _audio_file(slide)
        if not audio_file:
            errors.append(f"sync_config slide {index}: missing audio_file")
            continue

        audio_path = audio_dir / str(audio_file)
        if not audio_path.exists():
            errors.append(f"sync_config slide {index}: missing audio file {audio_file}")
            continue
        if audio_path.stat().st_size <= 0:
            errors.append(f"sync_config slide {index}: empty audio file {audio_file}")


def validate_sync(
    deck_path: Path,
    audio_dir: Path,
    records: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    result = _empty_result()
    errors = result["errors"]

    deck_path = Path(deck_path)
    audio_dir = Path(audio_dir)

    if not deck_path.exists():
        errors.append(f"HTML deck does not exist: {deck_path}")
    if not audio_dir.exists():
        errors.append(f"audio directory does not exist: {audio_dir}")
    if errors:
        return result

    parser = SlideParser()
    try:
        parser.feed(deck_path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"failed to parse HTML deck: {exc}")

    html_slides = parser.slides
    result["html_slides"] = html_slides
    _validate_html_slides(html_slides, errors)
    _validate_records(records, html_slides, errors)

    sync_config = _read_json_config(audio_dir / "sync_config.json", errors)
    timestamp_config = _read_json_config(audio_dir / "timestamp_config.json", errors)

    sync_slides = _compare_config_counts(
        "sync_config.json", sync_config, len(html_slides), errors
    )
    timestamp_slides = _compare_config_counts(
        "timestamp_config.json", timestamp_config, len(html_slides), errors
    )
    result["sync_slides"] = sync_slides
    result["timestamp_slides"] = timestamp_slides

    _validate_config_alignment(sync_slides, timestamp_slides, errors)
    _validate_audio_files(audio_dir, sync_slides, errors)

    result["ok"] = not errors
    return result


def load_records(path: str | Path) -> list[dict[str, Any]]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and isinstance(data.get("pages"), list):
        return data["pages"]
    raise ValueError("records must be a JSON list or an object with a pages list")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate speech-to-html slide/audio synchronization."
    )
    parser.add_argument("--html", required=True, help="Path to the generated HTML deck.")
    parser.add_argument("--audio-dir", required=True, help="Path to the audio directory.")
    parser.add_argument(
        "--records",
        help="Optional JSON records file. Supports a list or an object with pages.",
    )
    args = parser.parse_args(argv)

    try:
        records = load_records(args.records) if args.records else None
        result = validate_sync(Path(args.html), Path(args.audio_dir), records)
    except Exception as exc:
        result = {
            "ok": False,
            "errors": [str(exc)],
            "warnings": [],
            "html_slides": [],
            "sync_slides": [],
            "timestamp_slides": [],
        }

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
