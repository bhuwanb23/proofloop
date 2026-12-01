"""Connector schemas — the universal evidence and result contracts.

The verification engine must never see a provider-specific payload. Connectors
normalize every source into ``NormalizedArtifact`` and return ``ConnectorResult``.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field

from backend.core.severity import SeverityBand
from backend.core.taxonomy import FailureType, GapType, VerificationStatus


class RawEvidence(BaseModel):
    """A raw, unnormalized artifact fetched from a source."""

    source: str
    ref: str
    payload: Any = None
    meta: dict[str, Any] = Field(default_factory=dict)


class NormalizedArtifact(BaseModel):
    """Unified artifact representation shared by every connector."""

    artifact_id: str
    artifact_type: str
    source: str
    status: str = "unknown"  # success | failed | partial | missing | unknown
    evidence: dict[str, Any] = Field(default_factory=dict)
    metadata: dict[str, Any] = Field(default_factory=dict)
    captured_at: str = Field(default_factory=lambda: datetime.now(UTC).isoformat())


class ConnectorResult(BaseModel):
    """Unified connector output. Every connector returns exactly this shape."""

    status: VerificationStatus
    failure_type: FailureType | None = None
    reason: str
    claim_id: str
    artifact_id: str | None = None
    confidence: float = 0.0
    evidence: dict[str, Any] = Field(default_factory=dict)
    reason_code: str | None = None
    severity: SeverityBand | None = None


FAILURE_TO_GAP: dict[FailureType, GapType] = {
    FailureType.MISSING_ARTIFACT: GapType.MISSING,
    FailureType.WRONG_ARTIFACT: GapType.WRONG,
    FailureType.PARTIAL_COMPLETION: GapType.PARTIAL,
    FailureType.POLICY_MISMATCH: GapType.POLICY_MISMATCH,
    FailureType.STATE_DRIFT: GapType.STATE_DRIFT,
    FailureType.STALE_ARTIFACT: GapType.STALE,
}


def unknown_result(claim_id: str, reason: str, source: str = "") -> ConnectorResult:
    """Build an UNKNOWN result that never crashes the pipeline."""
    return ConnectorResult(
        status=VerificationStatus.UNKNOWN,
        failure_type=None,
        reason=reason,
        claim_id=claim_id,
        artifact_id=None,
        confidence=0.0,
        evidence={"source": source} if source else {},
    )
