"""Failure intelligence models (Stage 4.1)."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from backend.core.severity import SeverityBand
from backend.core.taxonomy import FailureType


class ClassifiedFailure(BaseModel):
    """A verification result turned into a meaningful failure category."""

    failure_id: str
    failure_type: FailureType
    verification_id: str
    claim_id: str
    claim_type: str = ""
    claim_text: str = ""
    gap_type: str | None = None
    reason_code: str | None = None
    source: str = ""
    severity: SeverityBand
    severity_score: int = 0
    confidence: float = 0.0
    summary: str
    evidence: list[dict[str, Any]] = Field(default_factory=list)
    grouping_key: str | None = None
    affected_count_hint: int | None = None
