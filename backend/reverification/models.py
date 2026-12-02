"""Reverification models (Stage 5.3)."""

from __future__ import annotations

from pydantic import BaseModel, Field


class ReverificationReport(BaseModel):
    reverification_id: str
    cluster: str
    before_count: int
    after_count: int
    improvement_percent: float
    improvement_band: str
    severity_before: str
    severity_after: str
    blast_radius_before: int
    blast_radius_after: int
    status: str
    executive_summary: str
    trend: list[int] = Field(default_factory=list)
