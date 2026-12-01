"""Golden tests for the demo dataset (the root build dependency)."""

from __future__ import annotations

import json
from pathlib import Path

from backend.core.taxonomy import FailureType

ROOT = Path(__file__).resolve().parents[2]
DEMO = ROOT / "demo"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_expected_has_three_scenarios() -> None:
    expected = load_json(DEMO / "expected" / "expected_failures.json")
    assert len(expected["scenarios"]) == 3
    assert expected["expected_claim_failures"] == 4
    assert expected["expected_failure_modes"] == 3


def test_every_trace_exists_and_has_spans() -> None:
    expected = load_json(DEMO / "expected" / "expected_failures.json")
    for scenario in expected["scenarios"]:
        trace = load_json(ROOT / scenario["trace"])
        assert trace["spans"], f"no spans in {scenario['trace']}"


def test_scenario_files_parse() -> None:
    scenario_files = sorted((DEMO / "scenarios").glob("*/scenario.json"))
    assert len(scenario_files) >= 3
    for scenario_file in scenario_files:
        scenario = load_json(scenario_file)
        assert scenario["id"]
        if "trace" in scenario:
            assert (ROOT / scenario["trace"]).exists()


def test_expected_failure_types_are_canonical() -> None:
    valid = {failure.value for failure in FailureType}
    expected = load_json(DEMO / "expected" / "expected_failures.json")
    for scenario in expected["scenarios"]:
        for claim in scenario["claims"]:
            assert claim["expected_failure_type"] in valid


def test_policy_versions_differ() -> None:
    v3 = (DEMO / "policies" / "policy_v3.md").read_text(encoding="utf-8")
    v4 = (DEMO / "policies" / "policy_v4.md").read_text(encoding="utf-8")
    assert "refund_window_days: 14" in v3
    assert "refund_window_days: 30" in v4
