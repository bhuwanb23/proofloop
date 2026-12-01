from __future__ import annotations

import json
from pathlib import Path

from backend.claim_intelligence import ClaimExtractionPipeline
from backend.clustering import FailureClusterer
from backend.connectors import default_registry
from backend.evidence_builder import EvidenceBuilder
from backend.failure_intelligence import FailureClassifier
from backend.verification import VerificationEngine

ROOT = Path(__file__).resolve().parents[2]


def test_policy_drift_evidence_packet() -> None:
    trace = json.loads((ROOT / "demo" / "traces" / "policy_drift.json").read_text(encoding="utf-8"))
    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(default_registry()).verify_all(claims)
    classified = FailureClassifier().classify_all(report.results)
    clusters = FailureClusterer().cluster(classified)
    results_map = {r.verification_id: r for r in report.results}
    packet = EvidenceBuilder().build(clusters[0], classified, results_map)
    assert packet.cluster_id == clusters[0].cluster_id
    assert packet.claim.statement
    assert packet.diff.diff_type == "version"
    assert packet.confidence >= 0.9
    assert packet.levels.executive
    assert packet.levels.engineer
    assert packet.levels.raw
    assert packet.failure_count == 1
    assert packet.affected_entities == 1


def test_evidence_deterministic() -> None:
    trace = json.loads((ROOT / "demo" / "traces" / "refund_failure.json").read_text(encoding="utf-8"))
    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(default_registry()).verify_all(claims)
    classified = FailureClassifier().classify_all(report.results)
    clusters = FailureClusterer().cluster(classified)
    results_map = {r.verification_id: r for r in report.results}
    a = EvidenceBuilder().build(clusters[0], classified, results_map).model_dump()
    b = EvidenceBuilder().build(clusters[0], classified, results_map).model_dump()
    assert a == b
