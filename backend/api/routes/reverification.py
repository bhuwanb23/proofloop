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


def _scale(clusters: list, total: int | None) -> list:
    if not total or not clusters:
        return clusters
    if len(clusters) == 1:
        clusters[0].failure_count = total
        clusters[0].affected_entities = total
        return clusters
    current = sum(max(1, c.failure_count) for c in clusters)
    for cluster in clusters:
        share = max(1, cluster.failure_count) / current
        scaled = max(1, round(total * share))
        cluster.failure_count = scaled
        cluster.affected_entities = scaled
    return clusters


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
    base_clusters = _scale(
        _clusters_from_trace(payload.baseline_trace, sources, payload.actor),
        payload.before_affected_count,
    )
    after_clusters = _scale(
        _clusters_from_trace(payload.after_trace, sources, payload.actor),
        payload.after_affected_count,
    )
    reports = ReverificationEngine().compare(base_clusters, after_clusters)
    return {
        "count": len(reports),
        "reports": [r.model_dump() for r in reports],
    }
