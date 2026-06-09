import importlib.util
import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VALIDATE_MAPPING = ROOT / "skills" / "speech-to-html" / "scripts" / "validate_mapping.py"
VALIDATE_SYNC = ROOT / "skills" / "speech-to-html" / "scripts" / "validate_sync.py"
BUILD_SPEECH_DECK = ROOT / "skills" / "speech-to-html" / "scripts" / "build_speech_deck.py"


def load_module(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_validate_design_records_requires_audio_text():
    module = load_module(VALIDATE_MAPPING)

    result = module.validate_design_records(
        [
            {
                "page_id": 1,
                "audio_text": "第一页口播内容讲的是家庭责任。",
                "content_atoms": {"headline": "家庭责任"},
            },
            {
                "page_id": 2,
                "content_atoms": {"headline": "缺音频"},
            },
        ]
    )

    assert not result["ok"]
    assert any("page 2" in error for error in result["errors"])


def test_validate_design_records_flags_untraceable_headline():
    module = load_module(VALIDATE_MAPPING)

    result = module.validate_design_records(
        [
            {
                "page_id": 1,
                "audio_text": "保险配置要先看家庭责任。",
                "content_atoms": {"headline": "火星移民计划"},
            }
        ]
    )

    assert not result["ok"]
    assert any("not traceable" in error for error in result["errors"])


def test_validate_design_records_rejects_unsupported_shared_cjk_phrase():
    module = load_module(VALIDATE_MAPPING)

    result = module.validate_design_records(
        [
            {
                "page_id": 1,
                "audio_text": "保险配置要先看家庭责任。",
                "content_atoms": {"headline": "家庭退休责任"},
            }
        ]
    )

    assert not result["ok"]
    assert any("not traceable" in error for error in result["errors"])


def test_validate_design_records_accepts_traceable_atoms():
    module = load_module(VALIDATE_MAPPING)

    result = module.validate_design_records(
        [
            {
                "page_id": 1,
                "audio_text": "保险配置要先看家庭责任，再看预算。",
                "content_atoms": {
                    "headline": "家庭责任",
                    "key_points": ["预算"],
                },
            }
        ]
    )

    assert result["ok"]
    assert result["errors"] == []


def write_sync_fixture(
    tmp_path,
    html='<div class="slide" data-index="1" data-audio-text="hello"></div>',
    sync_slides=None,
    timestamp_slides=None,
):
    deck = tmp_path / "deck.html"
    audio_dir = tmp_path / "audio"
    audio_dir.mkdir()

    deck.write_text(html, encoding="utf-8")
    (audio_dir / "01.mp3").write_bytes(b"audio")

    if sync_slides is None:
        sync_slides = [
            {
                "slide_index": 1,
                "audio_file": "01.mp3",
                "duration_seconds": 1.2,
            }
        ]
    if timestamp_slides is None:
        timestamp_slides = [
            {
                "slide_index": 1,
                "audio_file": "01.mp3",
                "duration_seconds": 1.2,
            }
        ]

    config = {
        "slide_count": 1,
        "slides": sync_slides,
    }
    timestamp_config = {
        "slide_count": 1,
        "slides": timestamp_slides,
    }
    (audio_dir / "sync_config.json").write_text(json.dumps(config), encoding="utf-8")
    (audio_dir / "timestamp_config.json").write_text(
        json.dumps(timestamp_config),
        encoding="utf-8",
    )
    return deck, audio_dir


def test_validate_sync_checks_html_audio_and_config(tmp_path):
    module = load_module(VALIDATE_SYNC)
    deck, audio_dir = write_sync_fixture(tmp_path)

    result = module.validate_sync(
        deck,
        audio_dir,
        [{"page_id": 1, "audio_text": "hello"}],
    )

    assert result["ok"] is True
    assert result["errors"] == []


def test_validate_sync_fails_when_slide_missing_audio_text(tmp_path):
    module = load_module(VALIDATE_SYNC)
    deck, audio_dir = write_sync_fixture(
        tmp_path,
        html='<div class="slide" data-index="1"></div>',
    )

    result = module.validate_sync(deck, audio_dir)

    assert result["ok"] is False
    assert any("data-audio-text" in error for error in result["errors"])


def test_validate_sync_fails_when_slide_missing_data_index(tmp_path):
    module = load_module(VALIDATE_SYNC)
    deck, audio_dir = write_sync_fixture(
        tmp_path,
        html='<div class="slide" data-audio-text="hello"></div>',
    )

    result = module.validate_sync(deck, audio_dir)

    assert result["ok"] is False
    assert any("data-index" in error for error in result["errors"])


def test_validate_sync_fails_when_config_slide_index_mismatches_html(tmp_path):
    module = load_module(VALIDATE_SYNC)
    slides = [
        {
            "slide_index": 2,
            "audio_file": "01.mp3",
            "duration_seconds": 1.2,
        }
    ]
    deck, audio_dir = write_sync_fixture(
        tmp_path,
        sync_slides=slides,
        timestamp_slides=slides,
    )

    result = module.validate_sync(deck, audio_dir)

    assert result["ok"] is False
    assert any("slide_index" in error and "HTML" in error for error in result["errors"])


def test_validate_sync_fails_when_config_slide_missing_duration(tmp_path):
    module = load_module(VALIDATE_SYNC)
    slides = [
        {
            "slide_index": 1,
            "audio_file": "01.mp3",
        }
    ]
    deck, audio_dir = write_sync_fixture(
        tmp_path,
        sync_slides=slides,
        timestamp_slides=slides,
    )

    result = module.validate_sync(deck, audio_dir)

    assert result["ok"] is False
    assert any("duration" in error for error in result["errors"])


def test_validate_sync_fails_when_record_page_id_mismatches_html_index(tmp_path):
    module = load_module(VALIDATE_SYNC)
    deck, audio_dir = write_sync_fixture(tmp_path)

    result = module.validate_sync(
        deck,
        audio_dir,
        [{"page_id": 2, "audio_text": "hello"}],
    )

    assert result["ok"] is False
    assert any("page_id" in error and "data-index" in error for error in result["errors"])


def test_validate_sync_fails_when_record_audio_text_mismatches_html(tmp_path):
    module = load_module(VALIDATE_SYNC)
    deck, audio_dir = write_sync_fixture(tmp_path)

    result = module.validate_sync(
        deck,
        audio_dir,
        [{"page_id": 1, "audio_text": "different"}],
    )

    assert result["ok"] is False
    assert any("audio_text" in error and "data-audio-text" in error for error in result["errors"])


def test_validate_sync_reads_utf8_bom_json(tmp_path):
    module = load_module(VALIDATE_SYNC)
    deck = tmp_path / "deck.html"
    audio_dir = tmp_path / "audio"
    records = tmp_path / "records.json"
    audio_dir.mkdir()

    deck.write_text(
        '<div class="slide" data-index="1" data-audio-text="hello"></div>',
        encoding="utf-8",
    )
    (audio_dir / "01.mp3").write_bytes(b"audio")
    config = {
        "slide_count": 1,
        "slides": [
            {
                "slide_index": 1,
                "audio_file": "01.mp3",
                "duration_seconds": 1.2,
            }
        ],
    }
    (audio_dir / "sync_config.json").write_text(
        json.dumps(config),
        encoding="utf-8-sig",
    )
    (audio_dir / "timestamp_config.json").write_text(
        json.dumps(config),
        encoding="utf-8-sig",
    )
    records.write_text(
        json.dumps({"pages": [{"page_id": 1, "audio_text": "hello"}]}),
        encoding="utf-8-sig",
    )

    result = module.validate_sync(
        deck,
        audio_dir,
        module.load_records(records),
    )

    assert result["ok"] is True
    assert result["errors"] == []


def test_build_speech_deck_stdout_is_json_and_logs_go_to_stderr(tmp_path):
    spetoppt_scripts = tmp_path / "spetoppt"
    spetoppt_scripts.mkdir()
    (spetoppt_scripts / "generate_ppt.py").write_text(
        """
def parse_mapping(mapping_text):
    print("parse log")
    return [{"audio": mapping_text.strip()}]


def generate_all(**kwargs):
    print("generate log")
    return {"quality_errors": [], "pages": len(kwargs["pages"])}
""".strip(),
        encoding="utf-8",
    )
    mapping = tmp_path / "mapping.md"
    mapping.write_text("hello", encoding="utf-8")

    completed = subprocess.run(
        [
            sys.executable,
            str(BUILD_SPEECH_DECK),
            "--mapping",
            str(mapping),
            "--output-dir",
            str(tmp_path / "out"),
            "--no-audio",
            "--spetoppt-scripts",
            str(spetoppt_scripts),
        ],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    assert completed.returncode == 0
    assert json.loads(completed.stdout) == {"quality_errors": [], "pages": 1}
    assert "parse log" in completed.stderr
    assert "generate log" in completed.stderr


def test_build_speech_deck_quality_errors_exit_nonzero(tmp_path):
    spetoppt_scripts = tmp_path / "spetoppt"
    spetoppt_scripts.mkdir()
    (spetoppt_scripts / "generate_ppt.py").write_text(
        """
def parse_mapping(mapping_text):
    return []


def generate_all(**kwargs):
    return {"quality_errors": ["bad"]}
""".strip(),
        encoding="utf-8",
    )
    mapping = tmp_path / "mapping.md"
    mapping.write_text("hello", encoding="utf-8")

    completed = subprocess.run(
        [
            sys.executable,
            str(BUILD_SPEECH_DECK),
            "--mapping",
            str(mapping),
            "--output-dir",
            str(tmp_path / "out"),
            "--spetoppt-scripts",
            str(spetoppt_scripts),
        ],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    assert completed.returncode == 1
    assert json.loads(completed.stdout)["quality_errors"] == ["bad"]
