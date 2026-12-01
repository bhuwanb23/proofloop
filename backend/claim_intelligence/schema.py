"""The universal claim contract."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from backend.core.taxonomy import ClaimType


class StructuredClaim(BaseModel):
    """A normalized, verifiable assertion extracted from a trace."""

    claim_id: str
    claim_type: str  # normalized action, e.g. "refund.execute"
    category: ClaimType
    actor: str = ""
    timestamp: str | None = None
    status: str = "success"  # asserted status: success | failed | partial
    confidence: float = 0.0
    entities: dict[str, Any] = Field(default_factory=dict)
    evidence: list[str] = Field(default_factory=list)
    source_span: str = ""
    text: str = ""

    @property
    def normalized_action(self) -> str:
        return self.claim_type


class RejectedClaim(BaseModel):
    """A candidate that failed validation."""

    text: str
    source_span: str
    reason: str
    action_guess: str | None = None


class ExtractionResult(BaseModel):
    """Output of the claim extraction pipeline."""

    claims: list[StructuredClaim] = Field(default_factory=list)
    rejected: list[RejectedClaim] = Field(default_factory=list)
