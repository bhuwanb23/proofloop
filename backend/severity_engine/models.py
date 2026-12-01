"""Severity engine models (Stage 4.2)."""

from __future__ import annotations

from pydantic import BaseModel

from backend.core.severity import SeverityBand
from backend.failure_intelligence.models import ClassifiedFailure


class SeverityResult(BaseModel):
    impact: int
    impact_type: str = "engineering"
    radius: int
    frequency: int
    severity_score: int
    severity: SeverityBand
    priority: str
    narrative: str


class PrioritizedFailure(BaseModel):
    failure: ClassifiedFailure
    severity: SeverityResult


class SeverityBandThresholds(BaseModel):
    critical: int = 500
    high: int = 200
    medium: int = 50
    low: int = 0
