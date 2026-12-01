"""Claim extraction endpoint (Stage 3.2)."""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from backend.api.responses import error_response
from backend.claim_intelligence import ClaimExtractionPipeline
from backend.schemas.contracts import (
    ClaimOut,
    ExtractClaimsRequest,
    ExtractClaimsResponse,
    RejectedClaimOut,
)

router = APIRouter(tags=["claims"])
_pipeline = ClaimExtractionPipeline()


@router.post("/claims/extract", response_model=ExtractClaimsResponse)
def extract_claims(
    payload: ExtractClaimsRequest,
) -> ExtractClaimsResponse | JSONResponse:
    """Extract structured claims from an agent trace."""
    if payload.trace is None:
        return error_response(
            404,
            "RUN_NOT_FOUND",
            "Run persistence is not implemented yet; send `trace` to extract claims.",
        )

    if not isinstance(payload.trace.get("spans"), list):
        return error_response(400, "INVALID_TRACE", "trace.spans must be a list.")

    result = _pipeline.extract(payload.trace, actor=payload.actor, run_id=payload.run_id)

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
        run_id=payload.run_id or payload.trace.get("run_id"),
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
