"""Stage 8.3 - Judge Test (30-Second Comprehension Validation) golden tests."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs" / "product"

REQUIRED_DOCS = (
    "JUDGE_TEST_PLAN.md",
    "COMPREHENSION_SCORECARD.md",
    "CONFUSION_LOG.md",
    "MESSAGING_FIXES.md",
    "TEST_REPORT.md",
)


def read(name: str) -> str:
    return (DOCS / name).read_text(encoding="utf-8")


def test_stage_8_3_docs_exist() -> None:
    missing = [name for name in REQUIRED_DOCS if not (DOCS / name).is_file()]
    assert not missing, f"Missing Stage 8.3 docs: {missing}"


def test_stage_8_3_judge_test_plan_has_protocol_and_groups() -> None:
    text = read("JUDGE_TEST_PLAN.md")
    for group in ("Group A", "Group B", "Group C"):
        assert group in text
    for step in ("Step 1", "Step 2", "Step 3"):
        assert step in text
    for q in ("Q1", "Q2", "Q3", "Q4", "Q5"):
        assert q in text
    assert "30 seconds" in text
    assert "LangSmith Test" in text
    assert "Memory Test" in text
    assert "80%" in text
    assert "Policy Drift" in text
    assert "386" in text


def test_stage_8_3_scorecard_has_dimensions_and_bands() -> None:
    text = read("COMPREHENSION_SCORECARD.md")
    for dim in ("Understanding", "Problem", "Differentiation", "Outcome", "Memorability"):
        assert dim in text
    assert "/50" in text
    assert "45+" in text
    assert "40+" in text
    assert "35-39" in text
    assert "Below 35" in text
    assert "≥ 10" in text or ">= 10" in text or "Minimum 10" in text or "≥10" in text


def test_stage_8_3_confusion_log_has_common_failures() -> None:
    text = read("CONFUSION_LOG.md")
    for cf in ("CF-1", "CF-2", "CF-3"):
        assert cf in text
    assert "LangSmith" in text
    assert "architecture" in text.lower()


def test_stage_8_3_messaging_fixes_locks_baseline() -> None:
    text = read("MESSAGING_FIXES.md")
    assert "It finds AI failures before customers do" in text
    assert "shows why they happened" in text
    assert "proves the fix worked" in text
    assert "Observability records what happened" in text
    assert "ProofLoop verifies reality" in text
    assert "386" in text


def test_stage_8_3_test_report_pending_human_validation() -> None:
    text = read("TEST_REPORT.md")
    assert "Stage 8.3" in text
    assert "IN PROGRESS" in text or "PENDING" in text
    assert "80%" in text
    assert "Human" in text
    assert "Exit Criteria" in text


def test_stage_8_3_judge_test_plan_success_definition() -> None:
    text = read("JUDGE_TEST_PLAN.md")
    assert "This finds AI failures before customers do" in text
    assert "shows why they happened" in text
    assert "proves the fix worked" in text
    assert "Verifies reality" in text or "verifies reality" in text.lower()