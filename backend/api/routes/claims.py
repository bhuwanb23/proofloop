"""Claim extraction endpoint (Stage 3.2)."""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from backend.api.responses import error_response
from backend.api.trace_validation import validate_trace
from backend.claim_intelligence import ClaimExtractionPipeline
from backend.schemas.contracts import (
    ClaimOut,
    ExtractClaimsRequest,
    ExtractClaimsResponse,
    RejectedClaimOut,
)
from backend.storage.repositories import RunRepository

router = APIRouter(tags=["claims"])
_pipeline = ClaimExtractionPipeline()
_runs = RunRepository()


@router.post("/claims/extract", response_model=ExtractClaimsResponse)
def extract_claims(
    payload: ExtractClaimsRequest,
) -> ExtractClaimsResponse | JSONResponse:
    """Extract structured claims from an agent trace."""
    if payload.trace is not None and payload.run_id is not None:
        return error_response(
            400,
            "AMBIGUOUS_INPUT",
            "Provide either run_id or trace, not both.",
        )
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

    run_id = payload.run_id or trace.get("run_id")
    result = _pipeline.extract(trace, actor=payload.actor, run_id=run_id)
    if run_id:
        run = _runs.get(run_id)
        if run:
            metrics = {
                **run.metrics,
                "claims_processed": len(result.claims),
                "rejected_claims": len(result.rejected),
            }
            _runs.update(run_id, status=run.status, metrics=metrics)

    claims = [
        ClaimOut(
            claim_id=claim.claim_id,
            claim_type=claim.claim_type,
            category=claim.category.value,
            text=claim.text,
            normalized_action=claim.normalized_action,
            source_span=claim.source_span,
            confidence=claim.confidence,
            payload=claim.entities,
            actor=claim.actor,
            status=claim.status,
            entities=claim.entities,
            evidence=claim.evidence,
            timestamp=claim.timestamp,
        )
        for claim in result.claims
    ]

    return ExtractClaimsResponse(
        run_id=run_id,
        claims=claims,
        rejected=[
            RejectedClaimOut(
                text=item.text,
                source_span=item.source_span,
                reason=item.reason,
                action_guess=item.action_guess,
            )
            for item in result.rejected
        ],
    )
