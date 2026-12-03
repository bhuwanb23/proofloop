"""Stage 9.1 - Hackathon Narrative (Submission Story) golden tests."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs" / "product"

REQUIRED_DOCS = (
    "NARRATIVE_LOCK.md",
    "HACKATHON_NARRATIVE.md",
)


def read(name: str) -> str:
    return (DOCS / name).read_text(encoding="utf-8")


def test_stage_9_1_docs_exist() -> None:
    missing = [name for name in REQUIRED_DOCS if not (DOCS / name).is_file()]
    assert not missing, f"Missing Stage 9.1 docs: {missing}"


def test_stage_9_1_narrative_has_structure() -> None:
    text = read("NARRATIVE_LOCK.md")
    for part in ("Problem", "Failure", "ProofLoop", "Result"):
        assert part in text
    assert "386" in text
    assert "95.8%" in text
    assert "confidently wrong" in text
    assert "reality gets the final vote" in text
    assert "catches AI failures before customers do" in text


def test_stage_9_1_has_30_second_version() -> None:
    text = read("NARRATIVE_LOCK.md")
    assert "30-Second Version" in text or "30 second" in text.lower()
    assert "386" in text and "16" in text


def test_stage_9_1_has_devpost_structure() -> None:
    text = read("NARRATIVE_LOCK.md")
    assert "Devpost" in text
    assert "Vision" in text
    assert "Impact" in text


def test_stage_9_1_has_narrative_lock() -> None:
    text = read("NARRATIVE_LOCK.md")
    assert "Narrative Lock" in text
    assert "370" in text
