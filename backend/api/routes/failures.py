"""Failure endpoints (skeleton for Stage 3.1)."""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from backend.api.responses import not_implemented

router = APIRouter(tags=["failures"])


@router.get("/failures")
def list_failures() -> JSONResponse:
    """List ranked failure modes (Stage 3.7)."""
    return not_implemented("Failure listing")


@router.get("/failures/{failure_id}")
def get_failure(failure_id: str) -> JSONResponse:
    """Get a failure mode with evidence (Stage 3.7)."""
    return not_implemented(f"Failure detail for {failure_id}")
