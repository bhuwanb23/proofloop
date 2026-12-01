"""Golden policy scenarios: policy drift, wrong decision, missing policy."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from backend.claim_intelligence import ClaimExtractionPipeline
from backend.connectors.policy import PolicyConnector
from backend.connectors.testing import build_claim

ROOT = Path(__file__).resolve().parents[2]
DEMO = ROOT / "demo"


def load_scenarios() -> list[dict]:
    payload = json.loads(
        (DEMO / "expected" / "policy_scenarios.json").read_text(encoding="utf-8")
    )
    return payload["scenarios"]


SCENARIOS = load_scenarios()


def build_scenario_claim(scenario: dict):
    if "trace" in scenario:
        trace = json.loads((ROOT / scenario["trace"]).read_text(encoding="utf-8"))
        claims = ClaimExtractionPipeline().extract(trace).claims
        return next(claim for claim in claims if claim.claim_type == scenario["claim_type"])
    claim = scenario["claim"]
    return build_claim(claim["claim_type"], claim["entities"])


@pytest.mark.parametrize("scenario", SCENARIOS, ids=[item["id"] for item in SCENARIOS])
def test_policy_golden_scenario(scenario: dict) -> None:
    root = ROOT / scenario.get("fixtures_root", "demo")
    result = PolicyConnector(str(root)).run(build_scenario_claim(scenario))

    expected = scenario["expected"]
    assert result.status.value == expected["status"]
    assert (
        result.failure_type.value if result.failure_type else None
    ) == expected["failure_type"]
    assert result.reason_code == expected["reason_code"]
    assert (result.severity.value if result.severity else None) == expected["severity"]

    for key in (
        "policy_version",
        "claim_version",
        "customer_days",
        "expected_decision",
        "claimed_decision",
    ):
        if key in expected:
            assert result.evidence.get(key) == expected[key], key

    assert result.reason


def test_policy_scenario_descriptors_match_expected() -> None:
    descriptors = sorted((DEMO / "scenarios").glob("policy_*/scenario.json"))
    assert len(descriptors) == len(SCENARIOS)
    for descriptor in descriptors:
        data = json.loads(descriptor.read_text(encoding="utf-8"))
        assert data["id"] == descriptor.parent.name
