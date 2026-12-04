"""Verification run endpoints."""

from __future__ import annotations

import base64
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, Header, Query
from fastapi.responses import JSONResponse

from backend.api.idempotency import replay, synchronized
from backend.api.responses import error_response
from backend.api.trace_validation import validate_trace
from backend.connectors.registry import default_registry
from backend.models.entities import VerificationRun
from backend.schemas.contracts import CreateRunRequest, RunResponse
from backend.storage.repositories import IdempotencyRepository, RunRepository

router = APIRouter(tags=["runs"])
_runs = RunRepository()
_idempotency = IdempotencyRepository()
_ROOT = Path(__file__).resolve().parents[3]
_FEATURED_TRACE = _ROOT / "demo" / "traces" / "policy_drift.json"
_FIXED_TRACE = _ROOT / "demo" / "traces" / "policy_drift_after.json"


def _encode_cursor(run: VerificationRun) -> str:
    value = json.dumps(
        {"timestamp": run.timestamp.isoformat(), "run_id": run.run_id},
        separators=(",", ":"),
    ).encode("utf-8")
    return base64.urlsafe_b64encode(value).decode("ascii").rstrip("=")


def _decode_cursor(cursor: str | None) -> tuple[str, str] | None:
    if not cursor:
        return None
    try:
        padding = "=" * (-len(cursor) % 4)
        value = json.loads(base64.urlsafe_b64decode(cursor + padding))
        timestamp = value["timestamp"]
        run_id = value["run_id"]
    except (KeyError, TypeError, ValueError, json.JSONDecodeError):
        return None
    if not isinstance(timestamp, str) or not isinstance(run_id, str):
        return None
    return timestamp, run_id


def _load_demo_trace(path: Path) -> dict[str, Any] | None:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return payload if isinstance(payload, dict) else None


def _run_response(run: VerificationRun) -> RunResponse:
    return RunResponse(
        run_id=run.run_id,
        name=run.name,
        status=run.status,
        source=run.source,
        timestamp=run.timestamp,
    )


@router.post("/runs", response_model=RunResponse, status_code=201)
@synchronized("create_run")
def create_run(
    payload: CreateRunRequest,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> RunResponse | JSONResponse:
    """Create and persist a verification run and its source trace."""
    replay_result = replay(
        _idempotency,
        "create_run",
        idempotency_key,
        payload.model_dump(mode="json"),
    )
    if isinstance(replay_result, JSONResponse):
        return replay_result
    key_hash = replay_result

    if payload.source not in {"upload", "demo"}:
        return error_response(
            400,
            "INVALID_SOURCE",
            "source must be either `upload` or `demo`.",
        )

    trace = payload.trace
    if payload.source == "demo" and trace is None:
        trace = _load_demo_trace(_FEATURED_TRACE)
    invalid = validate_trace(trace)
    if invalid:
        return invalid

    run = VerificationRun(
        run_id=str(uuid4()),
        name=payload.name,
        source=payload.source,
        timestamp=datetime.now(UTC),
    )
    _runs.create(run, trace)
    response = _run_response(run)
    if key_hash:
        _idempotency.save(
            "create_run",
            key_hash[0],
            key_hash[1],
            201,
            response.model_dump(mode="json"),
        )
    return response


@router.get("/runs")
def list_runs(
    limit: int = Query(default=50, ge=1, le=200),
    status: str | None = Query(default=None),
    cursor: str | None = Query(default=None),
) -> dict[str, Any]:
    """List the newest persisted verification runs."""
    before = _decode_cursor(cursor)
    if cursor and before is None:
        return error_response(400, "INVALID_CURSOR", "cursor is invalid.")
    runs = _runs.list(limit=limit + 1, status=status, before=before)
    next_cursor = None
    if len(runs) > limit:
        next_cursor = _encode_cursor(runs[limit - 1])
        runs = runs[:limit]
    return {
        "runs": [_run_response(run).model_dump(mode="json") for run in runs],
        "next_cursor": next_cursor,
    }


@router.get("/runs/{run_id}", response_model=None)
def get_run(run_id: str) -> dict[str, Any] | JSONResponse:
    """Return a persisted run and its latest processing metrics."""
    run = _runs.get(run_id)
    if run is None:
        return error_response(404, "RUN_NOT_FOUND", f"Run {run_id} does not exist.")

    metrics = run.metrics
    return {
        **_run_response(run).model_dump(mode="json"),
        "metrics": metrics,
        "counts": {
            "claims": metrics.get("claims_processed", 0),
            "artifacts": metrics.get("artifacts", 0),
            "results": metrics.get("results", 0),
            "failures": metrics.get(
                "failures",
                metrics.get("failed", 0)
                + metrics.get("partial", 0)
                + metrics.get("stale", 0),
            ),
            "fixes": metrics.get("fixes", 0),
        },
    }


@router.post("/runs/{run_id}/reverify", response_model=None)
def reverify_run(
    run_id: str,
    payload: dict[str, Any] | None = None,
    variant: str | None = Query(default=None),
) -> dict[str, Any] | JSONResponse:
    """Reverify a persisted run, optionally against the fixed demo variant."""
    run = _runs.get(run_id)
    if run is None:
        return error_response(404, "RUN_NOT_FOUND", f"Run {run_id} does not exist.")
    baseline = _runs.get_trace(run_id)
    if baseline is None:
        return error_response(400, "INVALID_TRACE", "The stored run trace is invalid.")

    body_variant = (payload or {}).get("variant")
    if variant and body_variant and variant != body_variant:
        return error_response(
            400,
            "INVALID_VARIANT",
            "The query and body variants must match.",
        )
    selected_variant = variant or body_variant or "current"
    if selected_variant not in {"current", "fixed"}:
        return error_response(400, "INVALID_VARIANT", "variant must be `current` or `fixed`.")
    if selected_variant == "fixed" and run.source != "demo":
        return error_response(
            409,
            "INVALID_STATE",
            "The fixed variant is only available for demo runs.",
        )
    after = baseline
    if selected_variant == "fixed" and run.source == "demo":
        after = _load_demo_trace(_FIXED_TRACE)
    if after is None:
        return error_response(400, "INVALID_TRACE", "The fixed demo trace is unavailable.")

    from backend.verification.engine import VerificationEngine

    engine = VerificationEngine(default_registry())
    before_report = engine.verify_trace(baseline, run_id=run_id)
    after_report = engine.verify_trace(after, run_id=run_id)
    before = _reverify_metrics(before_report)
    after_metrics = _reverify_metrics(after_report)
    _runs.update(run_id, status="completed", metrics=after_metrics)
    before_failures = before["failures"]
    after_failures = after_metrics["failures"]
    improvement = (
        round((before_failures - after_failures) / before_failures * 100, 1)
        if before_failures
        else 0.0
    )
    return {
        "run_id": run_id,
        "before": before,
        "after": after_metrics,
        "improvement_pct": improvement,
    }


def _reverify_metrics(report: Any) -> dict[str, Any]:
    metrics = report.metrics
    failures = metrics.failed + metrics.partial + metrics.stale
    return {
        "claims_processed": metrics.claims_processed,
        "verified": metrics.verdicts,
        "failed": metrics.failed,
        "partial": metrics.partial,
        "stale": metrics.stale,
        "failures": failures,
        "impact_score": metrics.impact_score,
        "results": len(report.results),
        "artifacts": len(
            {
                artifact_id
                for result in report.results
                for artifact_id in result.artifact_ids
                if artifact_id
            }
        ),
    }
