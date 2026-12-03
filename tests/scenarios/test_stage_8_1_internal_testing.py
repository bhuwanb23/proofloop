"""Stage 8.1 - Internal Testing golden tests."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs" / "product"

REQUIRED_DOCS = (
    "INTERNAL_TEST_PLAN.md",
    "EXPECTED_OUTPUTS.md",
    "TEST_DATA_MATRIX.md",
    "FAILURE_INJECTION_PLAN.md",
    "DEMO_VALIDATION_CHECKLIST.md",
    "SIGN_OFF_REPORT.md",
    "TEST_RESULTS.md",
)


def read(name: str) -> str:
    return (DOCS / name).read_text(encoding="utf-8")


def test_stage_8_1_docs_exist() -> None:
    missing = [name for name in REQUIRED_DOCS if not (DOCS / name).is_file()]
    assert not missing, f"Missing Stage 8.1 docs: {missing}"


def test_stage_8_1_test_plan_has_pyramid_and_groups() -> None:
    text = read("INTERNAL_TEST_PLAN.md")
    for group in ("A", "B", "C", "D", "E", "F", "G", "H", "I", "J"):
        assert f"| {group} |" in text or f"Group {group}" in text or f"- {group} " in text or f"Test Group {group}" in text
    assert "Testing pyramid" in text
    assert "Human validation" in text


def test_stage_8_1_expected_outputs_lock_numbers() -> None:
    text = read("EXPECTED_OUTPUTS.md")
    assert "87 → 2, 97.7%" in text
    assert "386 → 16, 95.8%" in text
    assert "52 → 5, 90.4%" in text
    assert "PASS" in text
    assert "STALE" in text
    assert "PARTIAL" in text


def test_stage_8_1_test_data_matrix_covers_scenarios() -> None:
    text = read("TEST_DATA_MATRIX.md")
    for scenario in ("Refund Missing", "Policy Drift", "Email Mismatch", "Healthy"):
        assert scenario in text
    assert "Stripe" in text and "Policy" in text and "Git" in text


def test_stage_8_1_failure_injection_covers_all_groups() -> None:
    text = read("FAILURE_INJECTION_PLAN.md")
    for heading in ("Claim extraction", "Connectors", "Verification engine", "Failure intelligence", "Severity", "Clustering", "Evidence", "Root cause", "Recommendation", "Reverification", "Demo"):
        assert heading in text


def test_stage_8_1_sign_off_is_go() -> None:
    text = read("SIGN_OFF_REPORT.md")
    assert "GO" in text
    assert "No critical defects" in text


def test_stage_8_1_test_results_covers_all_groups() -> None:
    text = read("TEST_RESULTS.md")
    for group in ("Group A", "Group B", "Group C", "Group D", "Group E", "Group F", "Group G", "Group H", "Group I", "Group J"):
        assert group in text
    assert "PASS" in text
    assert "Demo Test 1" in text
    assert "Human Validation" in text


def test_stage_8_1_demo_checklist_requires_live() -> None:
    text = read("DEMO_VALIDATION_CHECKLIST.md")
    assert "demo_check.py --live" in text
    assert "19/19" in text
    assert "WiFi disabled" in text
