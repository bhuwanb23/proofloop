from __future__ import annotations

import json
from pathlib import Path

from backend.claim_intelligence import ClaimExtractionPipeline
from backend.clustering import FailureClusterer
from backend.connectors import default_registry
from backend.evidence_builder import EvidenceBuilder
from backend.failure_intelligence import FailureClassifier
from backend.root_cause import RootCauseGenerator
from backend.verification import VerificationEngine

ROOT = Path(__file__).resolve().parents[2]


def test_policy_drift_root_cause() -> None:
    trace = json.loads((ROOT / "demo" / "traces" / "policy_drift.json").read_text(encoding="utf-8"))
    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(default_registry()).verify_all(claims)
    classified = FailureClassifier().classify_all(report.results)
    clusters = FailureClusterer().cluster(classified)
    results_map = {r.verification_id: r for r in report.results}
    packets = [EvidenceBuilder().build(c, classified, results_map) for c in clusters]
    rc = RootCauseGenerator().generate(cluster=clusters[0], evidence=packets[0], failure=classified[0])
    assert rc.category == "VersionDrift"
    assert rc.confidence >= 0.95
    assert "v3" in rc.description
    assert "v4" in rc.description
    assert rc.investigation_trail
    assert rc.candidates
    assert rc.confidence_band == "Very High"


def test_wrong_file_root_cause() -> None:
    trace = json.loads((ROOT / "demo" / "traces" / "git_claim_failure.json").read_text(encoding="utf-8"))
    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(default_registry()).verify_all(claims)
    classified = FailureClassifier().classify_all(report.results)
    clusters = FailureClusterer().cluster(classified)
    results_map = {r.verification_id: r for r in report.results}
    packets = [EvidenceBuilder().build(c, classified, results_map) for c in clusters]
    wrong = [c for c in clusters if "Wrong" in c.name or "File" in c.name][0]
    pkt = packets[clusters.index(wrong)]
    rc = RootCauseGenerator().generate(cluster=wrong, evidence=pkt, failure=next(f for f in classified if f.grouping_key == wrong.grouping_key))
    assert rc.category == "ImplementationError"
    assert rc.confidence >= 0.9
    assert rc.investigation_trail


def test_deterministic() -> None:
    trace = json.loads((ROOT / "demo" / "traces" / "refund_failure.json").read_text(encoding="utf-8"))
    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(default_registry()).verify_all(claims)
    classified = FailureClassifier().classify_all(report.results)
    clusters = FailureClusterer().cluster(classified)
    results_map = {r.verification_id: r for r in report.results}
    packets = [EvidenceBuilder().build(c, classified, results_map) for c in clusters]
    a = RootCauseGenerator().generate(cluster=clusters[0], evidence=packets[0], failure=classified[0]).model_dump()
    b = RootCauseGenerator().generate(cluster=clusters[0], evidence=packets[0], failure=classified[0]).model_dump()
    assert a == b


def test_low_confidence_labeled_possible() -> None:
    from backend.clustering.models import FailureCluster
    from backend.core.severity import SeverityBand
    from backend.core.taxonomy import FailureType
    from backend.root_cause import RootCauseGenerator

    cluster = FailureCluster(
        cluster_id="cluster_x",
        name="Unknown Pattern",
        failure_type=FailureType.STATE_DRIFT,
        source="unknown",
        reason_code="UNKNOWN_REASON",
        failure_count=2,
        severity=SeverityBand.LOW,
        severity_score=10,
        affected_entities=2,
        root_cause="unknown",
    )
    rc = RootCauseGenerator().generate(cluster=cluster, evidence=None, failure=None)
    assert rc.confidence < 0.60
    assert rc.definitive is False
    assert rc.label == "Possible Cause"
