"""Stage 8.4 - Scope Cleanup (Product Distillation) golden tests."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs" / "product"

REQUIRED_DOCS = (
    "SCOPE_CLEANUP_REPORT.md",
    "MVP_LOCK.md",
    "DEMO_GOLDEN_PATH.md",
    "V2_BACKLOG.md",
    "SCREEN_REDUCTION_REPORT.md",
    "FINAL_SUBMISSION_CHECKLIST.md",
)


def read(name: str) -> str:
    return (DOCS / name).read_text(encoding="utf-8")


def test_stage_8_4_docs_exist() -> None:
    missing = [name for name in REQUIRED_DOCS if not (DOCS / name).is_file()]
    assert not missing, f"Missing Stage 8.4 docs: {missing}"


def test_stage_8_4_scope_report_has_buckets() -> None:
    text = read("SCOPE_CLEANUP_REPORT.md")
    for bucket in ("KEEP", "HIDE", "DELETE"):
        assert bucket in text
    assert "Policy Drift" in text
    assert "386" in text
    assert "95.8%" in text
    assert "one sentence" in text.lower()


def test_stage_8_4_mvp_lock_is_frozen() -> None:
    text = read("MVP_LOCK.md")
    assert "FROZEN" in text or "frozen" in text.lower()
    assert "386" in text
    assert "95.8%" in text
    assert "Policy Drift" in text


def test_stage_8_4_golden_path_has_flow() -> None:
    text = read("DEMO_GOLDEN_PATH.md")
    for step in ("Customer Complaint", "Policy Drift", "Evidence", "Root Cause", "Fix", "386", "95.8%"):
        assert step in text


def test_stage_8_4_v2_backlog_defers_features() -> None:
    text = read("V2_BACKLOG.md")
    assert "V2" in text
    assert "Trace Explorer" in text
    assert "Multi-Tenancy" in text or "Multi-Tenancy" in text


def test_stage_8_4_screen_reduction_has_five() -> None:
    text = read("SCREEN_REDUCTION_REPORT.md")
    assert "Dashboard" in text
    assert "Evidence Viewer" in text
    assert "Fix Panel" in text
    assert "Before/After" in text
    assert "386" in text or "five" in text.lower()


def test_stage_8_4_final_checklist_has_exit_criteria() -> None:
    text = read("FINAL_SUBMISSION_CHECKLIST.md")
    assert "Exit Criteria" in text
    assert "FROZEN" in text or "frozen" in text.lower() or "Scope officially frozen" in text
    assert "docker compose up" in text
