"""Standard JSON responses for the API layer."""

from __future__ import annotations

from fastapi.responses import JSONResponse


def error_response(status_code: int, code: str, message: str, details: dict | None = None) -> JSONResponse:
    """Return the canonical error envelope."""
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "details": details or {},
            }
        },
    )


def not_implemented(feature: str) -> JSONResponse:
    """Placeholder for endpoints delivered in later Stage 3 sprints."""
    return error_response(
        501,
        "NOT_IMPLEMENTED",
        f"{feature} is scheduled for a later Stage 3 sprint.",
    )
