"""Validation shared by endpoints that accept agent traces."""

from __future__ import annotations

from typing import Any

from fastapi.responses import JSONResponse

from backend.api.responses import error_response


def validate_trace(trace: dict[str, Any] | None) -> JSONResponse | None:
    """Return a canonical error for malformed trace/span containers."""
    if trace is None:
        return error_response(400, "INVALID_TRACE", "trace.spans must be a list.")
    spans = trace.get("spans")
    if not isinstance(spans, list) or any(not isinstance(span, dict) for span in spans):
        return error_response(
            400,
            "INVALID_TRACE",
            "trace.spans must be a list of objects.",
        )
    return None
