"""Golden verification scenarios for the Stage 3.7 engine."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from backend.connectors import default_registry
from backend.connectors.git import GitConnector
from backend.connectors.policy import PolicyConnector
from backend.connectors.registry import ConnectorRegistry
from backend.connectors.stripe import StripeConnector
from backend.connectors.testing import build_claim
from backend.verification import VerificationEngine

ROOT = Path(__file__).resolve().parents[2]
DEMO = ROOT / "demo"


def load_scenarios() -> list[dict]:
    return json.loads((DEMO / "expected" / "verification_scenarios.json").read_text(encoding="utf-8"))["scenarios"]


SCENARIOS = load_scenarios()


def build_registry(scenario: dict) -> ConnectorRegistry:
    fixtures_root = scenario.get("fixtures_root") or "demo"
    abs_fixtures = ROOT / fixtures_root
    stripe_fixture = scenario.get("stripe_fixture")
    if stripe_fixture:
        stripe = StripeConnector(str(ROOT / "demo"), refund_fixture=stripe_fixture)
    else:
        stripe = StripeConnector(str(ROOT / "demo"))
    git_root = abs_fixtures if (abs_fixtures / "artifacts" / "git_repository.json").exists() else (ROOT / "demo")
    git = GitConnector(fixtures_root=str(git_root))
    policy = PolicyConnector(fixtures_root=str(ROOT / "demo"))
    return ConnectorRegistry([stripe, git, policy])


@pytest.mark.parametrize("scenario", SCENARIOS, ids=[s["id"] for s in SCENARIOS])
def test_verification_golden_scenario(scenario: dict) -> None:
    registry = build_registry(scenario)
    engine = VerificationEngine(registry)
    claim_data = scenario["claim"]
    claim = build_claim(claim_data["claim_type"], claim_data.get("entities", {}), text=claim_data.get("text", ""))
    result = engine.verify(claim)
    expected = scenario["expected"]
    assert result.status.value == expected["status"]
    assert result.gap_type == expected["gap_type"]
    assert (result.checks[0].reason_code if result.checks else None) == expected["reason_code"]
    assert (result.severity.value if result.severity else None) == expected["severity"]
    assert result.score == expected["score"]
    assert result.confidence == expected["confidence"]
    assert result.verification_id
    assert result.evidence
    assert result.rules_applied


def test_verification_trace_golden() -> None:
    import json as _json

    from backend.claim_intelligence import ClaimExtractionPipeline

    trace = _json.loads((ROOT / "demo" / "traces" / "git_claim_failure.json").read_text(encoding="utf-8"))
    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(default_registry()).verify_all(claims)
    statuses = [(r.claim_type, r.status.value) for r in report.results]
    assert ("email.send", "FAIL") in statuses
    assert ("file.modify", "FAIL") in statuses
    assert report.metrics.claims_processed == len(claims)
    assert report.metrics.unverified + report.metrics.verdicts == len(claims)
