"""Health endpoint."""

from __future__ import annotations

from fastapi import APIRouter

from backend import __version__
from backend.config import settings
from backend.storage.db import check_db

router = APIRouter(tags=["health"])


def build_health_payload() -> dict:
    """Build a health payload describing service and connector readiness."""
    return {
        "status": "ok",
        "version": __version__,
        "env": settings.app_env,
        "connectors": {
            "stripe": "configured" if settings.stripe_api_key else "not_configured",
            "git": "configured" if settings.git_repo_path else "not_configured",
            "policy": "configured" if settings.policy_path else "not_configured",
        },
        "llm": "configured" if (settings.openai_api_key or settings.anthropic_api_key) else "not_configured",
        "db": "ok" if check_db() else "error",
    }


@router.get("/health")
def health() -> dict:
    """Return service health."""
    return build_health_payload()
