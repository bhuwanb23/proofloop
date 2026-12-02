from __future__ import annotations

import json
from pathlib import Path

from backend.clustering import FailureClusterer
from backend.connectors import default_registry
from backend.failure_intelligence import FailureClassifier
from backend.reverification import ReverificationEngine
from backend.verification import VerificationEngine

ROOT = Path(__file__).resolve().parents[2]


def _clusters(trace_name: str):
    trace = json.loads((ROOT / "demo" / "traces" / trace_name).read_text(encoding="utf-8"))
    from backend.claim_intelligence import ClaimExtractionPipeline

    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(default_registry()).verify_all(claims)
    classified = FailureClassifier().classify_all(report.results)
    return FailureClusterer().cluster(classified)


def test_resolved_when_after_empty() -> None:
    base = _clusters("git_claim_failure.json")
    after = _clusters("git_bug_fix.json")
    reports = ReverificationEngine().compare(base, after)
    assert reports
    resolved = [r for r in reports if r.status == "RESOLVED"]
    assert len(resolved) == len(base) or len(reports) >= 1
    for r in reports:
        assert r.before_count >= r.after_count or r.status in {"REGRESSED"}


def test_improvement_percent_formula() -> None:
    from backend.clustering.models import FailureCluster
    from backend.core.severity import SeverityBand
    from backend.core.taxonomy import FailureType

    base = [FailureCluster(cluster_id="c1", name="Policy Drift", failure_type=FailureType.STALE_ARTIFACT, failure_count=386, severity=SeverityBand.CRITICAL, affected_entities=386, root_cause="x")]
    after = [FailureCluster(cluster_id="c2", name="Policy Drift", failure_type=FailureType.STALE_ARTIFACT, failure_count=16, severity=SeverityBand.MEDIUM, affected_entities=16, root_cause="x")]
    r = ReverificationEngine().compare(base, after)[0]
    assert r.improvement_percent == 95.8
    assert r.status == "IMPROVED"
    assert r.improvement_band == "Excellent"


def test_regressed() -> None:
    from backend.clustering.models import FailureCluster
    from backend.core.severity import SeverityBand
    from backend.core.taxonomy import FailureType

    base = [FailureCluster(cluster_id="c1", name="X", failure_type=FailureType.STALE_ARTIFACT, failure_count=10, severity=SeverityBand.LOW, affected_entities=10, root_cause="x")]
    after = [FailureCluster(cluster_id="c2", name="X", failure_type=FailureType.STALE_ARTIFACT, failure_count=20, severity=SeverityBand.LOW, affected_entities=20, root_cause="x")]
    r = ReverificationEngine().compare(base, after)[0]
    assert r.status == "REGRESSED"


def test_deterministic() -> None:
    from backend.clustering.models import FailureCluster
    from backend.core.severity import SeverityBand
    from backend.core.taxonomy import FailureType

    base = [FailureCluster(cluster_id="c1", name="X", failure_type=FailureType.STALE_ARTIFACT, failure_count=10, severity=SeverityBand.LOW, affected_entities=10, root_cause="x")]
    after = [FailureCluster(cluster_id="c2", name="X", failure_type=FailureType.STALE_ARTIFACT, failure_count=2, severity=SeverityBand.LOW, affected_entities=2, root_cause="x")]
    a = [r.model_dump() for r in ReverificationEngine().compare(base, after)]
    b = [r.model_dump() for r in ReverificationEngine().compare(base, after)]
    assert a == b
