"""Stage 9.3 - Demo Video (2-3 Minutes) golden tests."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs" / "product"
DEMO = ROOT / "demo"

REQUIRED_DOCS = (
    "DEMO_VIDEO_SPEC.md",
    "VIDEO_SPEC.md",
    "DEMO_VIDEO.md",
)


def read(name: str) -> str:
    return (DOCS / name).read_text(encoding="utf-8")


def test_stage_9_3_docs_exist() -> None:
    missing = [name for name in REQUIRED_DOCS if not (DOCS / name).is_file()]
    assert not missing, f"Missing Stage 9.3 docs: {missing}"


def test_stage_9_3_video_exists() -> None:
    assert (DEMO / "video" / "demo_backup.mp4").is_file()
    assert (DEMO / "video" / "manifest.json").is_file()


def test_stage_9_3_spec_has_duration() -> None:
    text = read("DEMO_VIDEO_SPEC.md")
    assert "150" in text
    assert "3 minutes" in text or "3 minutes" in text
    assert "1920" in text
    assert "30 FPS" in text or "30 fps" in text.lower()


def test_stage_9_3_spec_has_sections() -> None:
    text = read("DEMO_VIDEO_SPEC.md")
    for section in ("Opening", "Dashboard", "Evidence", "Fix", "Outcome", "Closing"):
        assert section in text
