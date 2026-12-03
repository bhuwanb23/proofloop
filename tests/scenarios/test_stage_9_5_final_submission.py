"""Stage 9.5 - Final Submission golden tests."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs" / "product"
DEMO = ROOT / "demo"

REQUIRED_DOCS = (
    "FINAL_SUBMISSION.md",
    "SUBMISSION_PACKAGE.md",
    "DEVPOST_SUBMISSION.md",
    "FINAL_SUBMISSION_PACKAGE.md",
)


def read(name: str) -> str:
    return (DOCS / name).read_text(encoding="utf-8")


def test_stage_9_5_docs_exist() -> None:
    missing = [name for name in REQUIRED_DOCS if not (DOCS / name).is_file()]
    assert not missing, f"Missing Stage 9.5 docs: {missing}"


def test_stage_9_5_video_exists() -> None:
    assert (DEMO / "video" / "demo_backup.mp4").is_file()


def test_stage_9_5_has_locked_numbers() -> None:
    text = read("FINAL_SUBMISSION.md")
    assert "386" in text and "16" in text and "95.8%" in text
    assert "519" in text


def test_stage_9_5_has_checklist() -> None:
    text = read("FINAL_SUBMISSION.md")
    assert "Submission Checklist" in text
    assert "README" in text
