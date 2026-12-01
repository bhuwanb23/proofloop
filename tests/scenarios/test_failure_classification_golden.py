"""Golden failure classification scenarios."""

from __future__ import annotations

import json
from pathlib import Path

from backend.claim_intelligence import ClaimExtractionPipeline
from backend.connectors import default_registry
from backend.failure_intelligence import FailureClassifier
from backend.verification import VerificationEngine

ROOT = Path(__file__).resolve().parents[2]


def test_trace_classification_golden() -> None:
    trace = json.loads((ROOT / "demo" / "traces" / "git_claim_failure.json").read_text(encoding="utf-8"))
    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(default_registry()).verify_all(claims)
    classified = FailureClassifier().classify_all(report.results)
    types = sorted(item.failure_type.value for item in classified)
    assert types == ["MISSING_ARTIFACT", "WRONG_ARTIFACT"]
    for item in classified:
        assert item.summary
        assert item.grouping_key


def test_deterministic_classification() -> None:
    trace = json.loads((ROOT / "demo" / "traces" / "refund_failure.json").read_text(encoding="utf-8"))
    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(default_registry()).verify_all(claims)
    a = [i.model_dump() for i in FailureClassifier().classify_all(report.results)]
    b = [i.model_dump() for i in FailureClassifier().classify_all(report.results)]
    assert a == b
