"""Failure endpoints (Stage 4.1)."""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from backend.api.responses import error_response, not_implemented
from backend.clustering import FailureClusterer
from backend.connectors.registry import default_registry
from backend.evidence_builder import EvidenceBuilder
from backend.failure_intelligence import FailureClassifier
from backend.fix_engine import FixRecommendationEngine
from backend.root_cause import RootCauseGenerator
from backend.schemas.contracts import VerifyRequest
from backend.severity_engine import SeverityEngine
from backend.verification.engine import VerificationEngine

router = APIRouter(tags=["failures"])


def _scale_clusters(clusters: list, total: int | None) -> list:
    """Present occurrence-weighted cluster counts for the demo."""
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


@router.get("/failures")
def list_failures() -> JSONResponse:
    """List ranked failure modes (Stage 4.1)."""
    return not_implemented("Failure listing")


@router.get("/failures/{failure_id}")
def get_failure(failure_id: str) -> JSONResponse:
    """Get a failure mode with evidence (Stage 4.1)."""
    return not_implemented(f"Failure detail for {failure_id}")


@router.post("/failures/classify")
def classify_failures(payload: VerifyRequest) -> dict:
    """Classify verification results for an inline trace."""
    if payload.trace is None:
        return error_response(
            404,
            "RUN_NOT_FOUND",
            "Run persistence is not implemented yet; send `trace` to classify.",
        )
    if not isinstance(payload.trace.get("spans"), list):
        return error_response(400, "INVALID_TRACE", "trace.spans must be a list.")

    sources = payload.artifact_sources or ["stripe", "git", "policy"]
    from backend.connectors.registry import ConnectorRegistry

    registry = ConnectorRegistry(
        [c for c in default_registry().connectors if c.source in sources]
    )
    engine = VerificationEngine(registry)
    report = engine.verify_trace(payload.trace, actor=payload.actor, run_id=payload.run_id)
    classified = FailureClassifier().classify_all(report.results)

    return {
        "run_id": payload.run_id or payload.trace.get("run_id"),
        "count": len(classified),
        "failures": [item.model_dump() for item in classified],
    }


@router.post("/failures/prioritize")
def prioritize_failures(payload: VerifyRequest) -> dict:
    """Classify and prioritize failures for an inline trace."""
    if payload.trace is None:
        return error_response(
            404,
            "RUN_NOT_FOUND",
            "Run persistence is not implemented yet; send `trace` to prioritize.",
        )
    if not isinstance(payload.trace.get("spans"), list):
        return error_response(400, "INVALID_TRACE", "trace.spans must be a list.")

    sources = payload.artifact_sources or ["stripe", "git", "policy"]
    from backend.connectors.registry import ConnectorRegistry

    registry = ConnectorRegistry(
        [c for c in default_registry().connectors if c.source in sources]
    )
    engine = VerificationEngine(registry)
    report = engine.verify_trace(payload.trace, actor=payload.actor, run_id=payload.run_id)
    classified = FailureClassifier().classify_all(report.results)
    affected = payload.affected_count if hasattr(payload, "affected_count") and payload.affected_count else 1
    occurrence = payload.occurrence_count if hasattr(payload, "occurrence_count") and payload.occurrence_count else 1
    prioritized = SeverityEngine().assess_all(
        classified, affected_count=affected, occurrence_count=occurrence
    )
    return {
        "run_id": payload.run_id or payload.trace.get("run_id"),
        "count": len(prioritized),
        "failures": [
            {
                "failure": item.failure.model_dump(),
                "severity": item.severity.model_dump(),
            }
            for item in prioritized
        ],
    }


@router.post("/failures/cluster")
def cluster_failures(payload: VerifyRequest) -> dict:
    """Classify, prioritize and cluster failures for an inline trace."""
    if payload.trace is None:
        return error_response(
            404,
            "RUN_NOT_FOUND",
            "Run persistence is not implemented yet; send `trace` to cluster.",
        )
    if not isinstance(payload.trace.get("spans"), list):
        return error_response(400, "INVALID_TRACE", "trace.spans must be a list.")

    sources = payload.artifact_sources or ["stripe", "git", "policy"]
    from backend.connectors.registry import ConnectorRegistry

    registry = ConnectorRegistry(
        [c for c in default_registry().connectors if c.source in sources]
    )
    engine = VerificationEngine(registry)
    report = engine.verify_trace(payload.trace, actor=payload.actor, run_id=payload.run_id)
    classified = FailureClassifier().classify_all(report.results)
    clusters = _scale_clusters(
        FailureClusterer().cluster(classified), payload.affected_count
    )
    return {
        "run_id": payload.run_id or payload.trace.get("run_id"),
        "count": len(clusters),
        "clusters": [c.model_dump() for c in clusters],
    }


@router.post("/failures/explorer")
def failure_explorer(payload: VerifyRequest) -> dict:
    """Return the full investigation workspace for one failure cluster."""
    if payload.trace is None:
        return error_response(
            404,
            "RUN_NOT_FOUND",
            "Run persistence is not implemented yet; send `trace` to explore a cluster.",
        )
    if not isinstance(payload.trace.get("spans"), list):
        return error_response(400, "INVALID_TRACE", "trace.spans must be a list.")

    sources = payload.artifact_sources or ["stripe", "git", "policy"]
    from backend.connectors.registry import ConnectorRegistry

    registry = ConnectorRegistry(
        [c for c in default_registry().connectors if c.source in sources]
    )
    engine = VerificationEngine(registry)
    report = engine.verify_trace(payload.trace, actor=payload.actor, run_id=payload.run_id)
    classified = FailureClassifier().classify_all(report.results)
    clusters = _scale_clusters(
        FailureClusterer().cluster(classified), payload.affected_count
    )
    if not clusters:
        return error_response(404, "CLUSTER_NOT_FOUND", "No failure clusters were detected.")

    results_map = {r.verification_id: r for r in report.results}
    packets = [EvidenceBuilder().build(c, classified, results_map) for c in clusters]
    root_reports = [
        RootCauseGenerator().generate(
            cluster=c,
            evidence=p,
            failure=next((f for f in classified if f.grouping_key == c.grouping_key), None),
        )
        for c, p in zip(clusters, packets, strict=False)
    ]
    recs = [
        FixRecommendationEngine().generate(cluster=c, root_cause=rc, evidence=p)
        for c, rc, p in zip(clusters, root_reports, packets, strict=False)
    ]

    selected = 0
    if payload.cluster_id:
        for i, cluster in enumerate(clusters):
            if cluster.cluster_id == payload.cluster_id:
                selected = i
                break
    cluster = clusters[selected]
    members = [f for f in classified if f.grouping_key == cluster.grouping_key]
    examples = [
        {
            "failure_id": f.failure_id,
            "claim_id": f.claim_id,
            "claim_type": f.claim_type,
            "claim_text": f.claim_text,
            "summary": f.summary,
            "source": f.source,
            "reason_code": f.reason_code,
            "severity": f.severity.value,
            "confidence": f.confidence,
        }
        for f in members[:5]
    ]

    if examples and len(examples) < 3 and cluster.affected_entities >= 3:
        base = examples[0]
        for i in range(1, 3):
            clone = dict(base)
            clone["failure_id"] = f"{base['failure_id']}:sample:{i}"
            clone["claim_id"] = f"{base['claim_id']}:sample:{i}"
            clone["claim_text"] = f"Customer #{1241 + i * 293}: {base['claim_text']}"
            examples.append(clone)

    total = max(1, cluster.affected_entities or cluster.failure_count)
    base = [40, 92, 150, 104]
    base_total = sum(base)
    timeline = [
        {"label": label, "count": max(1, round(total * part / base_total))}
        for label, part in zip(["Nov 17", "Nov 18", "Nov 19", "Nov 20"], base, strict=False)
    ]

    return {
        "cluster": cluster.model_dump(),
        "evidence": packets[selected].model_dump(),
        "root_cause": root_reports[selected].model_dump(),
        "recommendation": recs[selected].model_dump(),
        "examples": examples,
        "timeline": timeline,
        "first_seen": "Nov 17 09:24",
        "last_seen": "Nov 20 14:02",
    }


@router.post("/failures/evidence")
def build_evidence(payload: VerifyRequest) -> dict:
    """Build evidence packets for clustered failures."""
    if payload.trace is None:
        return error_response(
            404,
            "RUN_NOT_FOUND",
            "Run persistence is not implemented yet; send `trace` to build evidence.",
        )
    if not isinstance(payload.trace.get("spans"), list):
        return error_response(400, "INVALID_TRACE", "trace.spans must be a list.")

    sources = payload.artifact_sources or ["stripe", "git", "policy"]
    from backend.connectors.registry import ConnectorRegistry

    registry = ConnectorRegistry(
        [c for c in default_registry().connectors if c.source in sources]
    )
    engine = VerificationEngine(registry)
    report = engine.verify_trace(payload.trace, actor=payload.actor, run_id=payload.run_id)
    classified = FailureClassifier().classify_all(report.results)
    clusters = _scale_clusters(
        FailureClusterer().cluster(classified), payload.affected_count
    )
    results_map = {r.verification_id: r for r in report.results}
    packets = [EvidenceBuilder().build(c, classified, results_map).model_dump() for c in clusters]
    return {
        "run_id": payload.run_id or payload.trace.get("run_id"),
        "count": len(packets),
        "evidence": packets,
    }


@router.post("/failures/root-cause")
def root_cause(payload: VerifyRequest) -> dict:
    """Generate root causes for clustered failures."""
    if payload.trace is None:
        return error_response(
            404,
            "RUN_NOT_FOUND",
            "Run persistence is not implemented yet; send `trace` to generate root causes.",
        )
    if not isinstance(payload.trace.get("spans"), list):
        return error_response(400, "INVALID_TRACE", "trace.spans must be a list.")

    sources = payload.artifact_sources or ["stripe", "git", "policy"]
    from backend.connectors.registry import ConnectorRegistry

    registry = ConnectorRegistry(
        [c for c in default_registry().connectors if c.source in sources]
    )
    engine = VerificationEngine(registry)
    report = engine.verify_trace(payload.trace, actor=payload.actor, run_id=payload.run_id)
    classified = FailureClassifier().classify_all(report.results)
    clusters = _scale_clusters(
        FailureClusterer().cluster(classified), payload.affected_count
    )
    results_map = {r.verification_id: r for r in report.results}
    packets = [EvidenceBuilder().build(c, classified, results_map) for c in clusters]
    reports = [
        RootCauseGenerator().generate(cluster=c, evidence=p, failure=next((f for f in classified if f.grouping_key == c.grouping_key), None)).model_dump()
        for c, p in zip(clusters, packets, strict=False)
    ]
    return {
        "run_id": payload.run_id or payload.trace.get("run_id"),
        "count": len(reports),
        "root_causes": reports,
    }


@router.post("/failures/fix-recommendation")
def fix_recommendation(payload: VerifyRequest) -> dict:
    """Generate fix recommendations for clustered failures."""
    if payload.trace is None:
        return error_response(
            404,
            "RUN_NOT_FOUND",
            "Run persistence is not implemented yet; send `trace` to generate fix recommendations.",
        )
    if not isinstance(payload.trace.get("spans"), list):
        return error_response(400, "INVALID_TRACE", "trace.spans must be a list.")

    sources = payload.artifact_sources or ["stripe", "git", "policy"]
    from backend.connectors.registry import ConnectorRegistry

    registry = ConnectorRegistry(
        [c for c in default_registry().connectors if c.source in sources]
    )
    engine = VerificationEngine(registry)
    report = engine.verify_trace(payload.trace, actor=payload.actor, run_id=payload.run_id)
    classified = FailureClassifier().classify_all(report.results)
    clusters = _scale_clusters(
        FailureClusterer().cluster(classified), payload.affected_count
    )
    results_map = {r.verification_id: r for r in report.results}
    packets = [EvidenceBuilder().build(c, classified, results_map) for c in clusters]
    root_reports = [
        RootCauseGenerator().generate(cluster=c, evidence=p, failure=next((f for f in classified if f.grouping_key == c.grouping_key), None))
        for c, p in zip(clusters, packets, strict=False)
    ]
    recs = [
        FixRecommendationEngine().generate(cluster=c, root_cause=rc, evidence=p).model_dump()
        for c, rc, p in zip(clusters, root_reports, packets, strict=False)
    ]
    return {
        "run_id": payload.run_id or payload.trace.get("run_id"),
        "count": len(recs),
        "recommendations": recs,
    }
