"""Stage 7.4 - Judge Scenario golden tests."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs" / "product"

REQUIRED_DOCS = (
    "JUDGE_PLAYBOOK.md",
    "DEMO_SCORECARD.md",
    "OBJECTION_HANDLING.md",
    "30_SECOND_PITCH.md",
    "150_SECOND_SCRIPT.md",
    "HOSTILE_QA.md",
)


def read(name: str) -> str:
    return (DOCS / name).read_text(encoding="utf-8")


def test_stage_7_4_docs_exist() -> None:
    missing = [name for name in REQUIRED_DOCS if not (DOCS / name).is_file()]
    assert not missing, f"Missing Stage 7.4 docs: {missing}"


def test_stage_7_4_30_second_pitch_contains_memorability_line() -> None:
    text = read("30_SECOND_PITCH.md")
    assert "It finds AI failures before customers do" in text
    assert "shows why they happened" in text
    assert "proves the fix worked" in text


def test_stage_7_4_150_second_script_locks_timing_and_closing_line() -> None:
    text = read("150_SECOND_SCRIPT.md")
    assert "150" in text
    assert "180" in text
    assert "ProofLoop catches AI failures before your customers do." in text
    assert "386" in text
    assert "95.8%" in text


def test_stage_7_4_objection_handling_answers_langsmith() -> None:
    text = read("OBJECTION_HANDLING.md")
    assert "Why not LangSmith?" in text
    assert "records traces" in text.lower()
    assert "verifies whether" in text.lower()
    assert "Category differentiation" in text


def test_stage_7_4_judge_playbook_has_four_personas() -> None:
    text = read("JUDGE_PLAYBOOK.md")
    for label in ("Judge A", "Judge B", "Judge C", "Judge D"):
        assert label in text
    assert "Cold demo" in text
    assert "Technical scrutiny" in text
    assert "Startup challenge" in text
    assert "Skeptic challenge" in text
    assert "Minimum 10 full demo runs" in text


def test_stage_7_4_scorecard_target_45() -> None:
    text = read("DEMO_SCORECARD.md")
    assert "45+/50" in text
    assert "Minimum 10 full runs" in text
    for area in ("Clarity", "Speed", "Impact", "Memorability", "Confidence"):
        assert area in text


def test_stage_7_4_hostile_qa_covers_langsmith_comparison() -> None:
    text = read("HOSTILE_QA.md")
    assert "This is like LangSmith." in text
    assert "Interesting architecture." in text
    assert "Interesting observability platform." in text


def test_stage_7_4_backup_assets_exist() -> None:
    assert (ROOT / "demo" / "screenshots" / "02-dashboard.png").is_file()
    assert (ROOT / "demo" / "video" / "demo_backup.mp4").is_file()
    assert (ROOT / "demo" / "video" / "walkthrough.pdf").is_file()
