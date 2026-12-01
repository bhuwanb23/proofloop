"""Verification run endpoints (skeleton for Stage 3.1)."""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from backend.api.responses import not_implemented

router = APIRouter(tags=["runs"])


@router.post("/runs", status_code=201)
def create_run() -> JSONResponse:
    """Create a verification run (Stage 3.2)."""
    return not_implemented("Run creation")


@router.get("/runs")
def list_runs() -> JSONResponse:
    """List verification runs (Stage 3.2)."""
    return not_implemented("Run listing")


@router.get("/runs/{run_id}")
def get_run(run_id: str) -> JSONResponse:
    """Get a verification run (Stage 3.2)."""
    return not_implemented(f"Run detail for {run_id}")


@router.post("/runs/{run_id}/reverify")
def reverify_run(run_id: str) -> JSONResponse:
    """Re-verify a run (Stage 3.7)."""
    return not_implemented(f"Reverification for {run_id}")
