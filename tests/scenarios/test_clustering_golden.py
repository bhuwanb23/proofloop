"""Golden clustering scenarios."""

from __future__ import annotations

import json
from pathlib import Path

from backend.claim_intelligence import ClaimExtractionPipeline
from backend.clustering import FailureClusterer
from backend.connectors import default_registry
from backend.failure_intelligence import FailureClassifier
from backend.verification import VerificationEngine

ROOT = Path(__file__).resolve().parents[2]


def test_policy_drift_single_cluster() -> None:
    trace = json.loads((ROOT / "demo" / "traces" / "policy_drift.json").read_text(encoding="utf-8"))
    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(default_registry()).verify_all(claims)
    classified = FailureClassifier().classify_all(report.results)
    # Simulate 386 affected by replicating
    replicated = []
    for _i, item in enumerate(classified):
        for j in range(386):
            clone = item.model_copy(update={"failure_id": f"{item.failure_id}:{j}", "claim_id": f"{item.claim_id}:{j}"})
            replicated.append(clone)
    clusters = FailureClusterer().cluster(replicated)
    assert len(clusters) == 1
    assert clusters[0].failure_count == 386
    assert clusters[0].name == "Policy Drift"
    assert clusters[0].affected_entities == 386
