"""Domain entities (business concepts first)."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

from pydantic import BaseModel, Field

from backend.core.severity import SeverityBand
from backend.core.taxonomy import ClaimType, FailureType, GapType, VerificationStatus


def _uid() -> str:
    return str(uuid4())


def _now() -> datetime:
    return datetime.now(UTC)


class VerificationRun(BaseModel):
    """One analysis session."""

    run_id: str = Field(default_factory=_uid)
    name: str
    timestamp: datetime = Field(default_factory=_now)
    status: str = "created"
    source: str = "upload"
    trace_ref: str = ""
    metrics: dict = Field(default_factory=dict)


class Claim(BaseModel):
    """An AI assertion extracted from a trace."""

    claim_id: str = Field(default_factory=_uid)
    run_id: str
    claim_type: ClaimType = ClaimType.OTHER
    text: str
    normalized_action: str = ""
    source_span: str = ""
    confidence: float = 0.0
    payload: dict = Field(default_factory=dict)
    status: str = "extracted"


class Artifact(BaseModel):
    """Reality evidence fetched from a source."""

    artifact_id: str = Field(default_factory=_uid)
    artifact_type: str
    artifact_source: str
    artifact_data: dict = Field(default_factory=dict)
    normalized: dict | None = None
    version: str | None = None
    timestamp: datetime = Field(default_factory=_now)


class VerificationResult(BaseModel):
    """Outcome of comparing a claim against reality."""

    result_id: str = Field(default_factory=_uid)
    run_id: str
    claim_id: str
    artifact_id: str | None = None
    status: VerificationStatus
    gap_type: GapType
    score: float = 0.0
    reason: str = ""
    evidence: list[dict] = Field(default_factory=list)


class FailureMode(BaseModel):
    """A grouped, ranked failure."""

    failure_id: str = Field(default_factory=_uid)
    run_id: str
    category: FailureType
    name: str
    severity: SeverityBand
    severity_score: int
    occurrences: int = 1
    impact_score: int = 1
    frequency: int = 1
    blast_radius: int = 1
    root_cause: str | None = None
    affected_claim_ids: list[str] = Field(default_factory=list)


class FixSuggestion(BaseModel):
    """A suggested fix (preview only; never auto-applied)."""

    fix_id: str = Field(default_factory=_uid)
    failure_id: str
    explanation: str
    file: str | None = None
    line: int | None = None
    prompt: str | None = None
    patch: str | None = None
    confidence: float = 0.0
    applied: bool = False
