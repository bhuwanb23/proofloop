"""Stage 9.2 - Screenshots (Curated Visual Story) golden tests."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs" / "product"
DEMO = ROOT / "demo"

REQUIRED_DOCS = (
    "SCREENSHOT_PACK.md",
    "SCREENSHOTS.md",
    "SCREENSHOT_SPEC.md",
)

SCREENSHOTS = (
    "01-dashboard-hero.png",
    "02-evidence-view.png",
    "03-root-cause.png",
    "04-fix-panel.png",
    "05-before-after.png",
)


def read(name: str) -> str:
    return (DOCS / name).read_text(encoding="utf-8")


def test_stage_9_2_docs_exist() -> None:
    missing = [name for name in REQUIRED_DOCS if not (DOCS / name).is_file()]
    assert not missing, f"Missing Stage 9.2 docs: {missing}"


def test_stage_9_2_screenshots_exist() -> None:
    missing = [name for name in SCREENSHOTS if not (DEMO / "screenshots" / name).is_file()]
    assert not missing, f"Missing screenshots: {missing}"


def test_stage_9_2_pack_has_five() -> None:
    text = read("SCREENSHOT_PACK.md")
    for name in SCREENSHOTS:
        assert name in text
    assert "Dashboard" in text and "Evidence" in text and "Fix" in text and "Before/After" in text


def test_stage_9_2_pack_has_quality_rules() -> None:
    text = read("SCREENSHOT_PACK.md")
    assert "1920" in text
    assert "Avoid" in text
