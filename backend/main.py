"""ProofLoop FastAPI application entrypoint."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend import __version__
from backend.api import api_router
from backend.api.routes.health import build_health_payload
from backend.config import settings
from backend.storage.db import init_db
from backend.utils.logging import configure_logging

configure_logging()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize storage on startup."""
    init_db()
    yield


app = FastAPI(
    title="ProofLoop API",
    version=__version__,
    description="Reality Verification Layer for AI Systems.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/health", tags=["health"])
def root_health() -> dict:
    """Root health probe (also available at /api/v1/health)."""
    return build_health_payload()
