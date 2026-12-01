"""Verification engine models — the verdict layer.

The engine speaks only four verdict states (PASS / FAIL / PARTIAL / STALE).
``UNKNOWN`` is deliberately not a verdict: it means "no reality could be read",
which is reported separately as an unverifiable claim.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field

from backend.core.severity import SeverityBand


class VerificationState(StrEnum):
    """The four MVP verdict states."""

    PASS = "PASS"
    FAIL = "FAIL"
    PARTIAL = "PARTIAL"
    STALE = "STALE"


class ConfidenceLevel(StrEnum):
    DIRECT = "direct"
    STRONG = "strong"
    PARTIAL = "partial"
    AMBIGUOUS = "ambiguous"
    UNKNOWN = "unknown"


class GapCategory(StrEnum):
    """CamelCase gap labels matching the verification result schema."""

    NONE = "None"
    MISSING_ARTIFACT = "MissingArtifact"
    WRONG_ARTIFACT = "WrongArtifact"
    PARTIAL_COMPLETION = "PartialCompletion"
    POLICY_MISMATCH = "PolicyMismatch"
    STATE_DRIFT = "StateDrift"
    STALE_ARTIFACT = "StaleArtifact"


class SeverityAssessment(BaseModel):
    """Deterministic severity assessment for one verification."""

    score: int = 0
    band: SeverityBand = SeverityBand.LOW
    impact: int = 1
    frequency: int = 1
    blast_radius: int = 1
    profile: str = "default"


class CheckOutcome(BaseModel):
    """Outcome of one connector's comparison for a claim."""

    source: str
    connector: str = ""
    verdict: str
    gap_type: str | None = None
    reason_code: str | None = None
    severity: SeverityBand | None = None
    severity_score: int = 0
    score: float = 0.0
    confidence: float = 0.0
    artifact_id: str | None = None
    reason: str = ""
    evidence: dict[str, Any] = Field(default_factory=dict)


class UnverifiableClaim(BaseModel):
    """A claim for which no verdict could be produced."""

    claim_id: str
    claim_type: str
    claim_text: str = ""
    category: str = "other"
    reason: str
    sources: list[str] = Field(default_factory=list)
    checks: list[CheckOutcome] = Field(default_factory=list)


class VerificationResult(BaseModel):
    """A claim-vs-reality verdict. Exactly one of the four MVP states."""

    verification_id: str
    claim_id: str
    claim_type: str
    claim_text: str = ""
    category: str = "other"
    artifact_id: str | None = None
    artifact_ids: list[str] = Field(default_factory=list)
    status: VerificationState
    gap_type: str | None = None
    severity: SeverityBand | None = None
    severity_score: int = 0
    score: float = 0.0
    confidence: float = 0.0
    confidence_level: ConfidenceLevel = ConfidenceLevel.UNKNOWN
    reason: str = ""
    sources: list[str] = Field(default_factory=list)
    checks: list[CheckOutcome] = Field(default_factory=list)
    rules_applied: list[str] = Field(default_factory=list)
    rules_triggered: list[str] = Field(default_factory=list)
    evidence: list[dict[str, Any]] = Field(default_factory=list)
    grouping_key: str | None = None


class VerificationMetrics(BaseModel):
    claims_processed: int = 0
    verdicts: int = 0
    passed: int = 0
    failed: int = 0
    partial: int = 0
    stale: int = 0
    unverified: int = 0
    pass_rate: float = 0.0
    impact_score: int = 0
    highest_severity: SeverityBand | None = None
    highest_severity_score: int = 0
    by_gap: dict[str, int] = Field(default_factory=dict)


class VerificationReport(BaseModel):
    """Stable, deterministic aggregate output of the engine."""

    aggregate_status: VerificationState | None = None
    results: list[VerificationResult] = Field(default_factory=list)
    unverified: list[UnverifiableClaim] = Field(default_factory=list)
    metrics: VerificationMetrics = Field(default_factory=VerificationMetrics)
    claim_count: int = 0
    claim_ids: list[str] = Field(default_factory=list)
    grouping_keys: list[str] = Field(default_factory=list)
