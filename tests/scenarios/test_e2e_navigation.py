"""Stage 8.2 - Navigation and state management E2E tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from backend.main import app
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def test_demo_status_lists_three_scenarios(client: TestClient) -> None:
    response = client.get("/api/v1/demo/status")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ready"
    assert payload["offline"] is True
    assert len(payload["scenarios"]) == 3
    ids = {s["id"] for s in payload["scenarios"]}
    assert ids == {"scenario_a_refund_missing", "scenario_b_policy_drift", "scenario_c_email_mismatch"}


def test_demo_status_reports_150s_duration(client: TestClient) -> None:
    payload = client.get("/api/v1/demo/status").json()
    assert payload["demo_script_seconds"] == 150


def test_health_endpoint_ok(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_all_three_traces_load_and_extract() -> None:
    from backend.claim_intelligence import ClaimExtractionPipeline

    for name in ("refund_failure.json", "policy_drift.json", "git_claim_failure.json", "healthy.json"):
        trace = json.loads((ROOT / "demo" / "traces" / name).read_text(encoding="utf-8"))
        result = ClaimExtractionPipeline().extract(trace)
        assert result.claims, f"no claims extracted from {name}"


def test_scenario_switching_state_isolation() -> None:
    """Switching traces must not leak claims between scenarios."""
    from backend.connectors import default_registry
    from backend.verification import VerificationEngine

    a = json.loads((ROOT / "demo" / "traces" / "refund_failure.json").read_text())
    b = json.loads((ROOT / "demo" / "traces" / "policy_drift.json").read_text())

    ra = VerificationEngine(default_registry()).verify_trace(a)
    rb = VerificationEngine(default_registry()).verify_trace(b)

    # Each run is independent.
    assert ra.aggregate_status.value == "FAIL"
    assert rb.aggregate_status.value == "STALE"
    # Re-running does not mutate.
    ra2 = VerificationEngine(default_registry()).verify_trace(a)
    assert ra.aggregate_status == ra2.aggregate_status
    assert ra.metrics.failed == ra2.metrics.failed
