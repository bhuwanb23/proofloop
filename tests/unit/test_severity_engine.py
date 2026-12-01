from __future__ import annotations

import json
from pathlib import Path

from backend.claim_intelligence import ClaimExtractionPipeline
from backend.connectors import default_registry
from backend.failure_intelligence import FailureClassifier
from backend.severity_engine import SeverityEngine
from backend.verification import VerificationEngine

ROOT = Path(__file__).resolve().parents[2]


def _classified(trace_file: str):
    trace = json.loads((ROOT / "demo" / "traces" / trace_file).read_text(encoding="utf-8"))
    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(default_registry()).verify_all(claims)
    return FailureClassifier().classify_all(report.results)


def test_policy_drift_severity_demo() -> None:
    classified = _classified("policy_drift.json")
    prioritized = SeverityEngine().assess_all(classified, affected_count=386, occurrence_count=386)
    assert len(prioritized) == 1
    sev = prioritized[0].severity
    assert sev.impact == 10
    assert sev.radius == 8
    assert sev.frequency == 8
    assert sev.severity_score == 640
    assert sev.severity.value == "Critical"
    assert sev.priority == "Fix Immediately"


def test_refund_missing_severity_demo() -> None:
    classified = _classified("refund_failure.json")
    prioritized = SeverityEngine().assess_all(classified, affected_count=386, occurrence_count=386)
    sev = prioritized[0].severity
    assert sev.impact == 9
    assert sev.radius == 8
    assert sev.frequency == 8
    assert sev.severity_score == 576
    assert sev.severity.value == "Critical"


def test_wrong_file_low_severity() -> None:
    trace = json.loads((ROOT / "demo" / "traces" / "git_claim_failure.json").read_text(encoding="utf-8"))
    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(default_registry()).verify_all(claims)
    classified = FailureClassifier().classify_all(report.results)
    wrong = [c for c in classified if c.failure_type.value == "WRONG_ARTIFACT"][0]
    sev = SeverityEngine().assess(wrong, affected_count=1, occurrence_count=2)
    assert sev.impact == 5
    assert sev.radius == 1
    assert sev.frequency == 3
    assert sev.severity_score == 15
    assert sev.severity.value == "Low"


def test_ranking_order() -> None:
    classified = _classified("policy_drift.json") + _classified("refund_failure.json")
    prioritized = SeverityEngine().assess_all(classified, affected_count=386, occurrence_count=386)
    scores = [p.severity.severity_score for p in prioritized]
    assert scores == sorted(scores, reverse=True)


def test_narrative_contains_counts() -> None:
    classified = _classified("policy_drift.json")
    prioritized = SeverityEngine().assess_all(classified, affected_count=386, occurrence_count=386)
    assert "386 customers affected" in prioritized[0].severity.narrative
