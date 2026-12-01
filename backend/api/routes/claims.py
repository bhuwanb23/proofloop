"""Claim extraction endpoints (skeleton for Stage 3.1)."""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from backend.api.responses import not_implemented

router = APIRouter(tags=["claims"])


@router.post("/claims/extract")
def extract_claims() -> JSONResponse:
    """Extract structured claims from a run trace (Stage 3.2)."""
    return not_implemented("Claim extraction")
