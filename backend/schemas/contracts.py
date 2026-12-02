"""Pydantic request/response contracts (wire format)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: dict[str, Any] = Field(default_factory=dict)


class ErrorEnvelope(BaseModel):
    error: ErrorDetail


# --- Runs ---


class CreateRunRequest(BaseModel):
    name: str
    source: str = "upload"
    trace: dict[str, Any] | None = None


class RunResponse(BaseModel):
    run_id: str
    name: str
    status: str
    source: str
    timestamp: datetime


# --- Claims ---


class ExtractClaimsRequest(BaseModel):
    """Extract from an existing run or directly from an uploaded trace.

    Stage 3.2 supports inline traces; run lookup is added with run persistence.
    """

    run_id: str | None = None
    trace: dict[str, Any] | None = None
    actor: str | None = None


class ClaimOut(BaseModel):
    claim_id: str
    claim_type: str
    category: str = "other"
    text: str
    normalized_action: str
    source_span: str
    confidence: float
    payload: dict[str, Any] = Field(default_factory=dict)
    actor: str = ""
    status: str = "success"
    entities: dict[str, Any] = Field(default_factory=dict)
    evidence: list[str] = Field(default_factory=list)
    timestamp: str | None = None


class RejectedClaimOut(BaseModel):
    text: str
    source_span: str
    reason: str
    action_guess: str | None = None


class ExtractClaimsResponse(BaseModel):
    run_id: str | None = None
    claims: list[ClaimOut] = Field(default_factory=list)
    rejected: list[RejectedClaimOut] = Field(default_factory=list)


# --- Verification ---


class VerifyRequest(BaseModel):
    run_id: str | None = None
    trace: dict[str, Any] | None = None
    actor: str | None = None
    artifact_sources: list[str] = Field(default_factory=lambda: ["stripe", "git", "policy"])
    affected_count: int | None = None
    occurrence_count: int | None = None
    cluster_id: str | None = None


class VerifyMetrics(BaseModel):
    claims_processed: int = 0
    verified: int = 0
    passed: int = 0
    failed: int = 0
    partial: int = 0
    stale: int = 0
    unknown: int = 0
    unverified: int = 0
    pass_rate: float = 0.0
    impact_score: int = 0


class VerifyResponse(BaseModel):
    run_id: str | None = None
    status: str
    metrics: VerifyMetrics
    results: list[dict[str, Any]] = Field(default_factory=list)
    failures: list[dict[str, Any]] = Field(default_factory=list)
    report: dict[str, Any] = Field(default_factory=dict)


# --- Failures ---


class FailureSummary(BaseModel):
    failure_id: str
    category: str
    name: str
    severity: str
    severity_score: int
    occurrences: int


class FailureDetail(FailureSummary):
    run_id: str
    impact_score: int
    frequency: int
    blast_radius: int
    root_cause: str | None = None
    affected_claims: list[dict[str, Any]] = Field(default_factory=list)
    evidence: list[dict[str, Any]] = Field(default_factory=list)


# --- Fixes ---


class ReverifyRequest(BaseModel):
    baseline_trace: dict[str, Any] | None = None
    after_trace: dict[str, Any] | None = None
    actor: str | None = None
    artifact_sources: list[str] = Field(default_factory=lambda: ["stripe", "git", "policy"])
    before_affected_count: int | None = None
    after_affected_count: int | None = None


class FixSuggestionOut(BaseModel):
    fix_id: str
    explanation: str
    file: str | None = None
    line: int | None = None
    prompt: str | None = None
    patch: str | None = None
    confidence: float = 0.0
    applied: bool = False
