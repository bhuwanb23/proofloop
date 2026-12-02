"""Root cause models (Stage 5.1)."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field


class RootCauseCategory(StrEnum):
    CONFIGURATION = "Configuration"
    VERSION_DRIFT = "VersionDrift"
    MISSING_INTEGRATION = "MissingIntegration"
    STATE_SYNC = "StateSync"
    IMPLEMENTATION_ERROR = "ImplementationError"


class RootCauseCandidate(BaseModel):
    category: str
    description: str
    score: float


class RootCauseReport(BaseModel):
    root_cause_id: str
    cluster_id: str
    category: str
    description: str
    confidence: float
    confidence_band: str
    definitive: bool = True
    label: str = "Root Cause"
    evidence_summary: str
    investigation_trail: list[str] = Field(default_factory=list)
    candidates: list[RootCauseCandidate] = Field(default_factory=list)
