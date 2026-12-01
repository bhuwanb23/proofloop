"""Fix suggestion endpoints (skeleton for Stage 3.1)."""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from backend.api.responses import not_implemented

router = APIRouter(tags=["suggestions"])


@router.get("/suggestions/{failure_id}")
def get_suggestion(failure_id: str) -> JSONResponse:
    """Get fix recommendations for a failure (Stage 3.7)."""
    return not_implemented(f"Fix suggestions for {failure_id}")
