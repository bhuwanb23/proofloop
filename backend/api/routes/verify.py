"""Verification endpoint (Stage 3.7)."""

from __future__ import annotations

from fastapi import APIRouter, Header
from fastapi.responses import JSONResponse

from backend.api.idempotency import replay, synchronized
from backend.api.responses import error_response
from backend.api.trace_validation import validate_trace
from backend.connectors.registry import default_registry
from backend.schemas.contracts import VerifyMetrics, VerifyRequest, VerifyResponse
from backend.storage.repositories import IdempotencyRepository, RunRepository
from backend.verification.engine import VerificationEngine

router = APIRouter(tags=["verification"])
_runs = RunRepository()
_idempotency = IdempotencyRepository()


@router.post("/verify", response_model=VerifyResponse)
@synchronized("verify")
def verify(
    payload: VerifyRequest,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> VerifyResponse | JSONResponse:
    """Run the verification pipeline on an inline trace."""
    if payload.trace is not None and payload.run_id is not None:
        return error_response(
            400,
            "AMBIGUOUS_INPUT",
            "Provide either run_id or trace, not both.",
        )
    replay_result = replay(
        _idempotency,
        "verify",
        idempotency_key,
        payload.model_dump(mode="json"),
    )
    if isinstance(replay_result, JSONResponse):
        return replay_result
    key_hash = replay_result

    trace = payload.trace
    if trace is None and payload.run_id:
        trace = _runs.get_trace(payload.run_id)
        if trace is None:
            return error_response(
                404,
                "RUN_NOT_FOUND",
                f"Run {payload.run_id} does not exist.",
            )
    if trace is None:
        return error_response(404, "RUN_NOT_FOUND", "Provide a trace or an existing run_id.")

    invalid = validate_trace(trace)
    if invalid:
        return invalid

    sources = payload.artifact_sources or ["stripe", "git", "policy"]
    registry = default_registry()
    connectors = [c for c in registry.connectors if c.source in sources]
    from backend.connectors.registry import ConnectorRegistry

    engine = VerificationEngine(ConnectorRegistry(connectors))
    run_id = payload.run_id or trace.get("run_id")
    report = engine.verify_trace(trace, actor=payload.actor, run_id=run_id)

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
    if run_id:
        run = _runs.get(run_id)
        if run:
            _runs.update(
                run_id,
                status="completed",
                metrics={
                    **run.metrics,
                    "claims_processed": report.metrics.claims_processed,
                    "verified": report.metrics.verdicts,
                    "passed": report.metrics.passed,
                    "failed": report.metrics.failed,
                    "partial": report.metrics.partial,
                    "stale": report.metrics.stale,
                    "unverified": report.metrics.unverified,
                    "pass_rate": report.metrics.pass_rate,
                    "impact_score": report.metrics.impact_score,
                    "results": len(report.results),
                    "artifacts": len(
                        {
                            artifact_id
                            for result in report.results
                            for artifact_id in result.artifact_ids
                            if artifact_id
                        }
                    ),
                    "failures": report.metrics.failed
                    + report.metrics.partial
                    + report.metrics.stale,
                },
            )

    response = VerifyResponse(
        run_id=run_id,
        status=status,
        metrics=metrics,
        results=results,
        failures=failures,
        report=report.model_dump(),
    )
    if key_hash:
        _idempotency.save(
            "verify",
            key_hash[0],
            key_hash[1],
            200,
            response.model_dump(mode="json"),
        )
    return response
