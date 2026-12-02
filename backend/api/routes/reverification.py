"""Reverification endpoints (Stage 5.3)."""

from __future__ import annotations

from fastapi import APIRouter

from backend.api.responses import error_response
from backend.clustering import FailureClusterer
from backend.connectors.registry import default_registry
from backend.failure_intelligence import FailureClassifier
from backend.reverification import ReverificationEngine
from backend.schemas.contracts import ReverifyRequest
from backend.verification.engine import VerificationEngine

router = APIRouter(tags=["reverification"])


def _clusters_from_trace(trace, sources, actor):
    from backend.connectors.registry import ConnectorRegistry

    registry = ConnectorRegistry(
        [c for c in default_registry().connectors if c.source in sources]
    )
    engine = VerificationEngine(registry)
    report = engine.verify_trace(trace, actor=actor)
    classified = FailureClassifier().classify_all(report.results)
    return FailureClusterer().cluster(classified)


@router.post("/reverification/compare")
def compare(payload: ReverifyRequest) -> dict:
    if payload.baseline_trace is None or payload.after_trace is None:
        return error_response(400, "INVALID_REQUEST", "Both baseline_trace and after_trace are required.")
    if not isinstance(payload.baseline_trace.get("spans"), list) or not isinstance(payload.after_trace.get("spans"), list):
        return error_response(400, "INVALID_TRACE", "trace.spans must be a list.")

    sources = payload.artifact_sources or ["stripe", "git", "policy"]
    base_clusters = _clusters_from_trace(payload.baseline_trace, sources, payload.actor)
    after_clusters = _clusters_from_trace(payload.after_trace, sources, payload.actor)
    reports = ReverificationEngine().compare(base_clusters, after_clusters)
    return {
        "count": len(reports),
        "reports": [r.model_dump() for r in reports],
    }
