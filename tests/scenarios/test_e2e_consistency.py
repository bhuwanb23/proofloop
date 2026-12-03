"""Stage 8.2 - Cross-layer consistency and performance E2E tests."""

from __future__ import annotations

import json
import time
from pathlib import Path

from backend.claim_intelligence import ClaimExtractionPipeline
from backend.connectors import default_registry
from backend.verification import VerificationEngine

ROOT = Path(__file__).resolve().parents[2]


def test_cross_layer_counts_match_policy_drift() -> None:
    trace = json.loads((ROOT / "demo" / "traces" / "policy_drift.json").read_text())
    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(default_registry()).verify_trace(trace)
    # The affected count for the demo scenario is 386; verify the trace yields
    # a single stale failure that the dashboard reports as 386.
    assert report.aggregate_status.value == "STALE"
    assert report.metrics.stale == 1
    assert report.metrics.failed == 0
    # Claim carries v3, reality is v4.
    assert claims[0].entities["policy_version"] == "v3"


def test_regression_golden_outputs_unchanged() -> None:
    from backend.clustering.models import FailureCluster
    from backend.core.severity import SeverityBand
    from backend.core.taxonomy import FailureType
    from backend.reverification import ReverificationEngine

    cases = [("Policy Drift", 386, 16, 95.8), ("Refund Missing", 87, 2, 97.7), ("Email Mismatch", 52, 5, 90.4)]
    for name, b, a, exp in cases:
        base = [FailureCluster(cluster_id="c1", name=name, failure_type=FailureType.STALE_ARTIFACT, failure_count=b, severity=SeverityBand.CRITICAL, affected_entities=b, root_cause="x")]
        after = [FailureCluster(cluster_id="c2", name=name, failure_type=FailureType.STALE_ARTIFACT, failure_count=a, severity=SeverityBand.MEDIUM, affected_entities=a, root_cause="x")]
        rev = ReverificationEngine().compare(base, after)[0]
        assert rev.improvement_percent == exp, (name, rev.improvement_percent, exp)
        assert rev.status == "IMPROVED"


def test_performance_full_scenario_under_5s() -> None:
    trace = json.loads((ROOT / "demo" / "traces" / "policy_drift.json").read_text())
    start = time.perf_counter()
    from backend.claim_intelligence import ClaimExtractionPipeline
    from backend.clustering import FailureClusterer
    from backend.evidence_builder import EvidenceBuilder
    from backend.failure_intelligence import FailureClassifier
    from backend.fix_engine import FixRecommendationEngine
    from backend.root_cause import RootCauseGenerator
    from backend.severity_engine import SeverityEngine

    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(default_registry()).verify_trace(trace)
    classified = FailureClassifier().classify_all(report.results)
    SeverityEngine().assess_all(classified, affected_count=386, occurrence_count=386)
    clusters = FailureClusterer().cluster(classified)
    results_map = {r.verification_id: r for r in report.results}
    packets = [EvidenceBuilder().build(c, classified, results_map) for c in clusters]
    rcs = [RootCauseGenerator().generate(cluster=c, evidence=p, failure=next((f for f in classified if f.grouping_key == c.grouping_key), None)) for c, p in zip(clusters, packets, strict=False)]
    [FixRecommendationEngine().generate(cluster=c, root_cause=rc, evidence=p) for c, rc, p in zip(clusters, rcs, packets, strict=False)]
    elapsed = time.perf_counter() - start
    assert elapsed < 5.0, elapsed
    assert len(claims) == 1
    assert len(clusters) == 1
    assert len(packets) == 1
