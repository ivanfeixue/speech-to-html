#!/usr/bin/env python3
"""Validate that visual mapping atoms are traceable to page audio text."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


CJK_RE = re.compile(r"[\u4e00-\u9fff]")
WHITESPACE_RE = re.compile(r"\s+")


def _flatten_atoms(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        atoms: list[str] = []
        for item in value.values():
            atoms.extend(_flatten_atoms(item))
        return atoms
    if isinstance(value, list):
        atoms = []
        for item in value:
            atoms.extend(_flatten_atoms(item))
        return atoms
    return [str(value)]


def _without_whitespace(value: str) -> str:
    return WHITESPACE_RE.sub("", value)


def _traceable(atom: str, audio_text: str) -> bool:
    atom = str(atom).strip()
    audio_text = str(audio_text)

    if not atom:
        return True
    if atom in audio_text:
        return True

    compact_atom = _without_whitespace(atom)
    compact_audio = _without_whitespace(audio_text)
    if compact_atom and compact_atom in compact_audio:
        return True

    cjk_chars = CJK_RE.findall(compact_atom)
    if len(cjk_chars) >= 2:
        audio_chars = set(CJK_RE.findall(compact_audio))
        matched = sum(1 for char in cjk_chars if char in audio_chars)
        return matched >= (len(cjk_chars) / 2)

    return False


def validate_design_records(records: list[dict[str, Any]]) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    for index, record in enumerate(records, start=1):
        page_id = record.get("page_id", index)
        audio_text = str(record.get("audio_text") or "").strip()

        if not audio_text:
            errors.append(f"page {page_id}: missing audio_text")
            continue

        if not record.get("narrative_role"):
            warnings.append(f"page {page_id}: missing narrative_role")
        if not record.get("visual_intent"):
            warnings.append(f"page {page_id}: missing visual_intent")

        for atom in _flatten_atoms(record.get("content_atoms", {})):
            if not _traceable(atom, audio_text):
                errors.append(
                    f"page {page_id}: content atom not traceable to audio_text: {atom}"
                )

    return {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "page_count": len(records),
    }


def load_records(path: str | Path) -> list[dict[str, Any]]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and isinstance(data.get("pages"), list):
        return data["pages"]
    raise ValueError("input must be a JSON list or an object with a pages list")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate speech-to-html visual mapping records."
    )
    parser.add_argument("input", help="Path to a JSON mapping file.")
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print machine-readable JSON output.",
    )
    args = parser.parse_args(argv)

    try:
        result = validate_design_records(load_records(args.input))
    except Exception as exc:
        result = {
            "ok": False,
            "errors": [str(exc)],
            "warnings": [],
            "page_count": 0,
        }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for warning in result["warnings"]:
            print(f"WARNING: {warning}", file=sys.stderr)
        for error in result["errors"]:
            print(f"ERROR: {error}", file=sys.stderr)
        if result["ok"]:
            print(f"OK: validated {result['page_count']} pages")

    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
