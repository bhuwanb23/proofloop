from __future__ import annotations

from pathlib import Path

from backend.clustering import FailureClusterer
from backend.core.severity import SeverityBand
from backend.core.taxonomy import FailureType
from backend.failure_intelligence.models import ClassifiedFailure

ROOT = Path(__file__).resolve().parents[2]


def _make_failure(i: int, failure_type=FailureType.STALE_ARTIFACT, source="policy", reason="STALE_POLICY", grouping="g1") -> ClassifiedFailure:
    return ClassifiedFailure(
        failure_id=f"fail:{i}",
        failure_type=failure_type,
        verification_id=f"vrf:c{i}",
        claim_id=f"claim_{i}",
        claim_type="policy.apply",
        source=source,
        reason_code=reason,
        severity=SeverityBand.CRITICAL,
        severity_score=640,
        confidence=0.98,
        summary="Agent used refund policy v3 while v4 is active.",
        grouping_key=grouping,
    )


def test_clusters_identical_failures() -> None:
    failures = [_make_failure(i) for i in range(386)]
    clusters = FailureClusterer().cluster(failures)
    assert len(clusters) == 1
    c = clusters[0]
    assert c.failure_count == 386
    assert c.affected_entities == 386
    assert c.name == "Policy Drift"
    assert c.severity == SeverityBand.CRITICAL
    assert c.root_cause


def test_different_failures_separate() -> None:
    failures = [_make_failure(i) for i in range(5)] + [
        _make_failure(100 + i, failure_type=FailureType.MISSING_ARTIFACT, source="stripe", reason="MISSING_ARTIFACT", grouping="g2")
        for i in range(3)
    ]
    clusters = FailureClusterer().cluster(failures)
    assert len(clusters) == 2
    counts = sorted(c.failure_count for c in clusters)
    assert counts == [3, 5]


def test_cluster_deterministic() -> None:
    failures = [_make_failure(i) for i in range(10)]
    a = [c.model_dump() for c in FailureClusterer().cluster(failures)]
    b = [c.model_dump() for c in FailureClusterer().cluster(failures)]
    assert a == b


def test_cluster_examples_limited() -> None:
    failures = [_make_failure(i) for i in range(10)]
    c = FailureClusterer().cluster(failures)[0]
    assert len(c.examples) == 5
    assert c.failure_count == 10
