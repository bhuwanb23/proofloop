"""Stage 9.4 - Video Production Plan golden tests."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs" / "product"
DEMO = ROOT / "demo"

REQUIRED_DOCS = (
    "VIDEO_PRODUCTION_PLAN.md",
    "DEMO_PRODUCTION_PLAN.md",
    "PRODUCTION_PLAN.md",
    "STAGE_9_4_VIDEO.md",
    "RECORDING_CHECKLIST.md",
)


def read(name: str) -> str:
    return (DOCS / name).read_text(encoding="utf-8")


def test_stage_9_4_docs_exist() -> None:
    missing = [name for name in REQUIRED_DOCS if not (DOCS / name).is_file()]
    assert not missing, f"Missing Stage 9.4 docs: {missing}"


def test_stage_9_4_video_exists() -> None:
    assert (DEMO / "video" / "demo_backup.mp4").is_file()


def test_stage_9_4_plan_has_storyboard() -> None:
    text = read("VIDEO_PRODUCTION_PLAN.md")
    for scene in ("Scene 1", "Scene 2", "Scene 3", "Scene 4", "Scene 5", "Scene 6", "Scene 7"):
        assert scene in text
    assert "150" in text
    assert "1920" in text
    assert "H.264" in text or "H264" in text
    assert "subtitles" in text.lower() or "Subtitles" in text


def test_stage_9_4_plan_has_checklists() -> None:
    text = read("VIDEO_PRODUCTION_PLAN.md")
    assert "Recording Checklist" in text
    assert "Editing Rules" in text
    assert "Dry Run Test" in text
