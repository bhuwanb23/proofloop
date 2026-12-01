"""Verification endpoint (Stage 3.7)."""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from backend.api.responses import error_response
from backend.connectors.registry import default_registry
from backend.schemas.contracts import VerifyMetrics, VerifyRequest, VerifyResponse
from backend.verification.engine import VerificationEngine

router = APIRouter(tags=["verification"])


@router.post("/verify", response_model=VerifyResponse)
def verify(payload: VerifyRequest) -> VerifyResponse | JSONResponse:
    """Run the verification pipeline on an inline trace."""
    if payload.trace is None:
        return error_response(
            404,
            "RUN_NOT_FOUND",
            "Run persistence is not implemented yet; send `trace` to verify.",
        )

    if not isinstance(payload.trace.get("spans"), list):
        return error_response(400, "INVALID_TRACE", "trace.spans must be a list.")

    sources = payload.artifact_sources or ["stripe", "git", "policy"]
    registry = default_registry()
    connectors = [c for c in registry.connectors if c.source in sources]
    from backend.connectors.registry import ConnectorRegistry

    engine = VerificationEngine(ConnectorRegistry(connectors))
    report = engine.verify_trace(payload.trace, actor=payload.actor, run_id=payload.run_id)

    metrics = VerifyMetrics(
        claims_processed=report.metrics.claims_processed,
        verified=report.metrics.verdicts,
        passed=report.metrics.passed,
        failed=report.metrics.failed,
        partial=report.metrics.partial,
        stale=report.metrics.stale,
        unknown=0,
        unverified=report.metrics.unverified,
        pass_rate=report.metrics.pass_rate,
        impact_score=report.metrics.impact_score,
    )

    results = [result.model_dump() for result in report.results]
    failures = [
        result.model_dump()
        for result in report.results
        if result.status.value in {"FAIL", "PARTIAL", "STALE"}
    ]

    status = report.aggregate_status.value if report.aggregate_status is not None else "UNVERIFIED"

    return VerifyResponse(
        run_id=payload.run_id or payload.trace.get("run_id"),
        status=status,
        metrics=metrics,
        results=results,
        failures=failures,
        report=report.model_dump(),
    )
