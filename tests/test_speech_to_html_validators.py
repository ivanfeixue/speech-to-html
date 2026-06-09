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
