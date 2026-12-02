from __future__ import annotations

import json
from pathlib import Path

from backend.claim_intelligence import ClaimExtractionPipeline
from backend.clustering import FailureClusterer
from backend.connectors import default_registry
from backend.evidence_builder import EvidenceBuilder
from backend.failure_intelligence import FailureClassifier
from backend.fix_engine import FixRecommendationEngine
from backend.root_cause import RootCauseGenerator
from backend.verification import VerificationEngine

ROOT = Path(__file__).resolve().parents[2]


def test_policy_drift_fix_recommendation() -> None:
    trace = json.loads((ROOT / "demo" / "traces" / "policy_drift.json").read_text(encoding="utf-8"))
    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(default_registry()).verify_all(claims)
    classified = FailureClassifier().classify_all(report.results)
    clusters = FailureClusterer().cluster(classified)
    results_map = {r.verification_id: r for r in report.results}
    packets = [EvidenceBuilder().build(c, classified, results_map) for c in clusters]
    rcs = [RootCauseGenerator().generate(cluster=c, evidence=p, failure=classified[0]) for c, p in zip(clusters, packets, strict=False)]
    rec = FixRecommendationEngine().generate(cluster=clusters[0], root_cause=rcs[0], evidence=packets[0])
    assert rec.priority == "HIGH"
    assert rec.location == "services/policy_loader.py"
    assert "policy_loader" in rec.location
    assert rec.strategy == "Policy Fix"
    assert rec.patch_label
    assert rec.location_confidence >= 0.9
    assert rec.patch_preview
    assert rec.verification_steps
    assert "Problem:" in rec.prompt
    assert "Root Cause:" in rec.prompt
    assert "Goal:" in rec.prompt
    assert "Constraints:" in rec.prompt
    assert rec.confidence >= 0.95


def test_wrong_file_fix_recommendation() -> None:
    trace = json.loads((ROOT / "demo" / "traces" / "git_claim_failure.json").read_text(encoding="utf-8"))
    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(default_registry()).verify_all(claims)
    classified = FailureClassifier().classify_all(report.results)
    clusters = FailureClusterer().cluster(classified)
    results_map = {r.verification_id: r for r in report.results}
    packets = [EvidenceBuilder().build(c, classified, results_map) for c in clusters]
    rcs = [RootCauseGenerator().generate(cluster=c, evidence=p, failure=next((f for f in classified if f.grouping_key == c.grouping_key), None)) for c, p in zip(clusters, packets, strict=False)]
    wrong = [c for c in clusters if "Wrong" in c.name or "File" in c.name][0]
    idx = clusters.index(wrong)
    rec = FixRecommendationEngine().generate(cluster=wrong, root_cause=rcs[idx], evidence=packets[idx])
    assert rec.location == "services/auth_service.py"
    assert rec.patch_preview


def test_deterministic() -> None:
    trace = json.loads((ROOT / "demo" / "traces" / "refund_failure.json").read_text(encoding="utf-8"))
    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(default_registry()).verify_all(claims)
    classified = FailureClassifier().classify_all(report.results)
    clusters = FailureClusterer().cluster(classified)
    results_map = {r.verification_id: r for r in report.results}
    packets = [EvidenceBuilder().build(c, classified, results_map) for c in clusters]
    rcs = [RootCauseGenerator().generate(cluster=c, evidence=p, failure=classified[0]) for c, p in zip(clusters, packets, strict=False)]
    a = FixRecommendationEngine().generate(cluster=clusters[0], root_cause=rcs[0], evidence=packets[0]).model_dump()
    b = FixRecommendationEngine().generate(cluster=clusters[0], root_cause=rcs[0], evidence=packets[0]).model_dump()
    assert a == b
