"""Golden financial scenarios for the Stripe connector."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from backend.connectors.stripe import StripeConnector
from backend.connectors.testing import build_claim

ROOT = Path(__file__).resolve().parents[2]
DEMO = ROOT / "demo"


def load_scenarios() -> list[dict]:
    payload = json.loads(
        (DEMO / "expected" / "stripe_scenarios.json").read_text(encoding="utf-8")
    )
    return payload["scenarios"]


SCENARIOS = load_scenarios()


@pytest.mark.parametrize("scenario", SCENARIOS, ids=[item["id"] for item in SCENARIOS])
def test_stripe_golden_scenario(scenario: dict) -> None:
    connector = StripeConnector(str(DEMO), refund_fixture=scenario["fixture"])
    claim = build_claim(scenario["claim"]["claim_type"], scenario["claim"]["entities"])
    result = connector.run(claim)

    expected = scenario["expected"]
    assert result.status.value == expected["status"]
    assert (
        result.failure_type.value if result.failure_type else None
    ) == expected["failure_type"]
    assert result.reason_code == expected["reason_code"]
    assert (result.severity.value if result.severity else None) == expected["severity"]
    assert result.reason


def test_scenario_descriptors_match_expected() -> None:
    descriptors = sorted((DEMO / "scenarios").glob("stripe_*/scenario.json"))
    assert len(descriptors) == len(SCENARIOS)
    for descriptor in descriptors:
        data = json.loads(descriptor.read_text(encoding="utf-8"))
        assert data["id"] == descriptor.parent.name
