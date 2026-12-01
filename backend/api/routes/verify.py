"""Verification endpoint (skeleton for Stage 3.1)."""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from backend.api.responses import not_implemented

router = APIRouter(tags=["verification"])


@router.post("/verify")
def verify() -> JSONResponse:
    """Run the verification pipeline (Stage 3.7)."""
    return not_implemented("Verification pipeline")
