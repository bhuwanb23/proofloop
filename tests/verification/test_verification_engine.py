"""Verification engine contract tests (Stage 3.7)."""

from __future__ import annotations

import json
from pathlib import Path

from backend.claim_intelligence import ClaimExtractionPipeline
from backend.connectors import default_registry
from backend.verification import VerificationEngine, VerificationState

ROOT = Path(__file__).resolve().parents[2]


def test_engine_returns_four_state_verdict_for_supported_claim() -> None:
    trace = json.loads((ROOT / "demo" / "traces" / "refund_failure.json").read_text(encoding="utf-8"))
    claims = ClaimExtractionPipeline().extract(trace).claims
    engine = VerificationEngine(default_registry())
    report = engine.verify_all(claims)
    assert report.results
    for result in report.results:
        assert result.status in {VerificationState.PASS, VerificationState.FAIL, VerificationState.PARTIAL, VerificationState.STALE}
        assert result.verification_id.startswith("vrf:")
        assert result.evidence


def test_engine_unverifiable_for_unsupported_claim() -> None:
    from backend.claim_intelligence.schema import StructuredClaim

    claim = StructuredClaim(
        claim_id="claim_unsupported",
        claim_type="totally.made.up",
        category=__import__("backend.core.taxonomy", fromlist=["ClaimType"]).ClaimType.OTHER,
        text="something",
    )
    engine = VerificationEngine(default_registry())
    outcome = engine.verify(claim)
    assert outcome.__class__.__name__ == "UnverifiableClaim"
    assert outcome.reason


def test_engine_deterministic_output() -> None:
    trace = json.loads((ROOT / "demo" / "traces" / "policy_drift.json").read_text(encoding="utf-8"))
    claims = ClaimExtractionPipeline().extract(trace).claims
    engine = VerificationEngine(default_registry())
    first = engine.verify_all(claims).model_dump()
    second = engine.verify_all(claims).model_dump()
    assert first == second
