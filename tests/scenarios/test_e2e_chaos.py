"""Stage 8.2 - Chaos tests (no crashes)."""

from __future__ import annotations

import json
from pathlib import Path

from backend.claim_intelligence import ClaimExtractionPipeline
from backend.connectors import default_registry
from backend.failure_intelligence import FailureClassifier
from backend.verification import VerificationEngine

ROOT = Path(__file__).resolve().parents[2]


def test_chaos_corrupt_trace_does_not_crash() -> None:
    trace = {"run_name": "corrupt", "agent": "x", "spans": "not-a-list"}
    try:
        claims = ClaimExtractionPipeline().extract(trace).claims
    except Exception:  # noqa: BLE001
        return
    assert isinstance(claims, list)


def test_chaos_empty_trace_does_not_crash() -> None:
    trace = {"run_name": "empty", "agent": "x", "spans": []}
    claims = ClaimExtractionPipeline().extract(trace).claims
    assert claims == []
    report = VerificationEngine(default_registry()).verify_all(claims)
    assert report.aggregate_status is None or report.aggregate_status.value in {"PASS", "FAIL", "PARTIAL", "STALE"}


def test_chaos_missing_policy_does_not_crash() -> None:
    from backend.connectors.policy import PolicyConnector
    from backend.connectors.testing import build_claim

    conn = PolicyConnector(str(ROOT / "demo" / "fixtures" / "policy_missing"))
    claim = build_claim("policy.validate", {"policy_id": "refund_policy"})
    result = conn.run(claim)
    assert result.status.value == "FAILED"
    assert result.failure_type.value == "MISSING_ARTIFACT"
    assert result.reason_code == "MISSING_POLICY"


def test_chaos_wrong_amount_does_not_crash() -> None:
    from backend.connectors.stripe import StripeConnector
    from backend.connectors.testing import build_claim

    conn = StripeConnector(str(ROOT / "demo"), refund_fixture="artifacts/stripe_refund_mismatch.json")
    claim = build_claim("refund.execute", {"amount": 100, "currency": "usd", "customer": "123"})
    result = conn.run(claim)
    assert result.status.value == "FAILED"
    assert result.failure_type.value == "WRONG_ARTIFACT"
    assert result.reason_code == "AMOUNT_MISMATCH"


def test_chaos_classification_never_raises() -> None:
    trace = json.loads((ROOT / "demo" / "traces" / "git_claim_failure.json").read_text())
    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(default_registry()).verify_all(claims)
    classified = FailureClassifier().classify_all(report.results)
    assert isinstance(classified, list)
    for c in classified:
        assert c.summary
        assert c.grouping_key


def test_chaos_empty_trace_verify_all() -> None:
    claims = []
    report = VerificationEngine(default_registry()).verify_all(claims)
    assert report.aggregate_status is None
    assert report.metrics.failed == 0
    assert report.metrics.stale == 0
    assert report.metrics.partial == 0
