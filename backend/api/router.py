"""Aggregate API router."""

from fastapi import APIRouter

from backend.api.routes import (
    claims,
    demo,
    failures,
    health,
    reverification,
    runs,
    suggestions,
    verify,
)

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(demo.router)
api_router.include_router(runs.router)
api_router.include_router(claims.router)
api_router.include_router(verify.router)
api_router.include_router(failures.router)
api_router.include_router(reverification.router)
api_router.include_router(suggestions.router)
