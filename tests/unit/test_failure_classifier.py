from __future__ import annotations

import json
from pathlib import Path

from backend.claim_intelligence import ClaimExtractionPipeline
from backend.connectors import default_registry
from backend.failure_intelligence import ClassifiedFailure, FailureClassifier
from backend.failure_intelligence.taxonomy import FAILURE_TYPE_DESCRIPTIONS
from backend.verification import VerificationEngine

ROOT = Path(__file__).resolve().parents[2]


def test_pass_result_is_not_classified() -> None:
    from backend.claim_intelligence.ontology import ACTION_CATEGORY, ClaimAction
    from backend.claim_intelligence.schema import StructuredClaim

    claim = StructuredClaim(
        claim_id="c_pass",
        claim_type="policy.apply",
        category=ACTION_CATEGORY[ClaimAction.POLICY_APPLY],
        text="Applied policy v4.",
        entities={"policy_version": "v4", "window_days": 30},
    )
    result = VerificationEngine(default_registry()).verify(claim)
    assert result.status.value == "PASS"
    assert FailureClassifier().classify(result) is None


def test_missing_artifact_classified() -> None:
    trace = json.loads((ROOT / "demo" / "traces" / "refund_failure.json").read_text(encoding="utf-8"))
    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(default_registry()).verify_all(claims)
    classified = FailureClassifier().classify_all(report.results)
    assert len(classified) == 1
    item = classified[0]
    assert isinstance(item, ClassifiedFailure)
    assert item.failure_type.value == "MISSING_ARTIFACT"
    assert item.summary
    assert item.confidence >= 0.9
    assert item.evidence
    assert item.failure_id.startswith("fail:")
    assert item.verification_id == report.results[0].verification_id


def test_policy_drift_classified_as_stale() -> None:
    trace = json.loads((ROOT / "demo" / "traces" / "policy_drift.json").read_text(encoding="utf-8"))
    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(default_registry()).verify_all(claims)
    classified = FailureClassifier().classify_all(report.results)
    assert classified[0].failure_type.value == "STALE_ARTIFACT"
    assert "v3" in classified[0].summary or "v4" in classified[0].summary


def test_all_failures_have_descriptions() -> None:
    from backend.core.taxonomy import FailureType

    for ft in FailureType:
        assert ft in FAILURE_TYPE_DESCRIPTIONS
