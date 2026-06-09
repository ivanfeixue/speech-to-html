#!/usr/bin/env python3
"""Build a speech-to-html deck by wrapping the installed spetoppt-g1 renderer."""

from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import json
import sys
from pathlib import Path
from typing import Any, Callable


DEFAULT_SPETOPPT = Path.home() / ".codex" / "skills" / "spetoppt-g1" / "scripts"


def import_spetoppt(spetoppt_scripts: Path) -> tuple[Callable[..., Any], Callable[[str], Any]]:
    generate_ppt = spetoppt_scripts / "generate_ppt.py"
    if not generate_ppt.exists():
        raise FileNotFoundError(generate_ppt)

    scripts_path = str(spetoppt_scripts)
    if scripts_path not in sys.path:
        sys.path.insert(0, scripts_path)

    spec = importlib.util.spec_from_file_location("speech_to_html_spetoppt_generate_ppt", generate_ppt)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot import {generate_ppt}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    return module.parse_mapping, module.generate_all


def build(
    mapping: Path,
    output_dir: Path,
    title: str,
    style: str,
    voice: str,
    auto_audio: bool,
    spetoppt_scripts: Path,
) -> dict:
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
    parser = argparse.ArgumentParser(
        description="Build a speech-to-html deck using the installed spetoppt-g1 renderer."
    )
    parser.add_argument("--mapping", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--title", default="Speech To HTML Deck")
    parser.add_argument("--style", default="magazine-pro")
    parser.add_argument("--voice", default="zh-CN-YunyangNeural")
    parser.add_argument("--no-audio", action="store_true")
    parser.add_argument("--spetoppt-scripts", default=DEFAULT_SPETOPPT, type=Path)
    args = parser.parse_args()

    captured = io.StringIO()
    with contextlib.redirect_stdout(captured):
        result = build(
            mapping=args.mapping,
            output_dir=args.output_dir,
            title=args.title,
            style=args.style,
            voice=args.voice,
            auto_audio=not args.no_audio,
            spetoppt_scripts=args.spetoppt_scripts,
        )
    logs = captured.getvalue()
    if logs:
        print(logs, file=sys.stderr, end="")

    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    return 1 if result.get("quality_errors") else 0


if __name__ == "__main__":
    raise SystemExit(main())
