"""Stage 8.2 - End-to-end golden path tests."""

from __future__ import annotations

import json
from pathlib import Path

from backend.claim_intelligence import ClaimExtractionPipeline
from backend.clustering import FailureClusterer
from backend.connectors import default_registry
from backend.evidence_builder import EvidenceBuilder
from backend.failure_intelligence import FailureClassifier
from backend.fix_engine import FixRecommendationEngine
from backend.reverification import ReverificationEngine
from backend.root_cause import RootCauseGenerator
from backend.severity_engine import SeverityEngine
from backend.verification import VerificationEngine

ROOT = Path(__file__).resolve().parents[2]


def _pipeline(trace_name: str, affected: int):
    trace = json.loads((ROOT / "demo" / "traces" / trace_name).read_text(encoding="utf-8"))
    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(default_registry()).verify_trace(trace)
    classified = FailureClassifier().classify_all(report.results)
    prioritized = SeverityEngine().assess_all(classified, affected_count=affected, occurrence_count=affected)
    clusters = FailureClusterer().cluster(classified)
    results_map = {r.verification_id: r for r in report.results}
    packets = [EvidenceBuilder().build(c, classified, results_map) for c in clusters]
    rcs = [RootCauseGenerator().generate(cluster=c, evidence=p, failure=next((f for f in classified if f.grouping_key == c.grouping_key), None)) for c, p in zip(clusters, packets, strict=False)]
    recs = [FixRecommendationEngine().generate(cluster=c, root_cause=rc, evidence=p) for c, rc, p in zip(clusters, rcs, packets, strict=False)]
    return claims, report, classified, prioritized, clusters, packets, rcs, recs


def test_e2e_refund_missing() -> None:
    claims, report, classified, prioritized, clusters, packets, rcs, recs = _pipeline("refund_failure.json", 87)
    # Step 1: claim extraction
    assert len(claims) == 1
    assert claims[0].claim_type == "refund.execute"
    assert claims[0].entities["amount"] == 50
    # Step 2/3: verification
    assert report.aggregate_status.value == "FAIL"
    # Step 4: classification
    assert classified[0].failure_type.value == "MISSING_ARTIFACT"
    # Step 5: severity
    assert classified[0].severity.value == "Critical"
    # Step 6: clustering
    assert len(clusters) == 1
    assert "Missing Refund" in clusters[0].name or "Refund" in clusters[0].name
    # Step 7: evidence
    assert packets[0].diff.diff_type == "missing"
    assert packets[0].diff.expected == "refund object"
    # Step 8: root cause
    assert rcs[0].description
    assert "persist" in rcs[0].description.lower() or "confirmation" in rcs[0].description.lower()
    # Step 9: recommendation
    assert recs[0].location
    assert recs[0].prompt
    # Step 10: reverification
    from backend.clustering.models import FailureCluster
    from backend.core.severity import SeverityBand
    from backend.core.taxonomy import FailureType
    base = [FailureCluster(cluster_id="c1", name=clusters[0].name, failure_type=FailureType.MISSING_ARTIFACT, failure_count=87, severity=SeverityBand.CRITICAL, affected_entities=87, root_cause="x")]
    after = [FailureCluster(cluster_id="c2", name=clusters[0].name, failure_type=FailureType.MISSING_ARTIFACT, failure_count=2, severity=SeverityBand.LOW, affected_entities=2, root_cause="x")]
    rev = ReverificationEngine().compare(base, after)[0]
    assert rev.improvement_percent == 97.7
    assert rev.status == "IMPROVED"


def test_e2e_policy_drift() -> None:
    claims, report, classified, prioritized, clusters, packets, rcs, recs = _pipeline("policy_drift.json", 386)
    assert len(claims) == 1
    assert claims[0].claim_type == "policy.apply"
    assert claims[0].entities["policy_version"] == "v3"
    assert report.aggregate_status.value == "STALE"
    assert classified[0].failure_type.value == "STALE_ARTIFACT"
    assert classified[0].severity.value == "Critical"
    assert len(clusters) == 1
    assert clusters[0].name == "Policy Drift"
    assert clusters[0].affected_entities == 1  # single failure instance; 386 via affected_count
    assert packets[0].diff.diff_type == "version"
    assert packets[0].diff.expected == "v3"
    assert packets[0].diff.actual == "v4"
    assert "v3" in rcs[0].description and "v4" in rcs[0].description
    assert recs[0].location == "services/policy_loader.py"
    assert all(k in recs[0].prompt for k in ("Problem", "Cause", "Goal", "Constraints"))
    from backend.clustering.models import FailureCluster
    from backend.core.severity import SeverityBand
    from backend.core.taxonomy import FailureType
    base = [FailureCluster(cluster_id="c1", name="Policy Drift", failure_type=FailureType.STALE_ARTIFACT, failure_count=386, severity=SeverityBand.CRITICAL, affected_entities=386, root_cause="x")]
    after = [FailureCluster(cluster_id="c2", name="Policy Drift", failure_type=FailureType.STALE_ARTIFACT, failure_count=16, severity=SeverityBand.MEDIUM, affected_entities=16, root_cause="x")]
    rev = ReverificationEngine().compare(base, after)[0]
    assert rev.improvement_percent == 95.8
    assert rev.status == "IMPROVED"


def test_e2e_email_mismatch() -> None:
    claims, report, classified, prioritized, clusters, packets, rcs, recs = _pipeline("git_claim_failure.json", 52)
    assert len(claims) == 2
    assert {c.claim_type for c in claims} == {"email.send", "file.modify"}
    assert report.aggregate_status.value == "FAIL"
    types = sorted(c.failure_type.value for c in classified)
    assert types == ["MISSING_ARTIFACT", "WRONG_ARTIFACT"]
    # wrong file severity at classified level is High
    wrong = [c for c in classified if c.failure_type.value == "WRONG_ARTIFACT"][0]
    assert wrong.severity.value == "High"
    assert len(clusters) == 2
    # reverification
    from backend.clustering.models import FailureCluster
    from backend.core.severity import SeverityBand
    from backend.core.taxonomy import FailureType
    base = [FailureCluster(cluster_id="c1", name="Missing Notifications", failure_type=FailureType.MISSING_ARTIFACT, failure_count=52, severity=SeverityBand.HIGH, affected_entities=52, root_cause="x")]
    after = [FailureCluster(cluster_id="c2", name="Missing Notifications", failure_type=FailureType.MISSING_ARTIFACT, failure_count=5, severity=SeverityBand.LOW, affected_entities=5, root_cause="x")]
    rev = ReverificationEngine().compare(base, after)[0]
    assert rev.improvement_percent == 90.4
    assert rev.status == "IMPROVED"


def test_e2e_healthy_trace() -> None:
    trace = json.loads((ROOT / "demo" / "traces" / "healthy.json").read_text(encoding="utf-8"))
    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(default_registry()).verify_trace(trace)
    assert len(claims) == 1
    assert claims[0].claim_type == "policy.apply"
    assert claims[0].entities["policy_version"] == "v4"
    assert report.aggregate_status.value == "PASS"
    assert report.metrics.failed == 0
    assert report.metrics.stale == 0
    assert report.metrics.partial == 0
