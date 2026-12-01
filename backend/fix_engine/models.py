"""Fix recommendation models (Stage 5.2)."""

from __future__ import annotations

from pydantic import BaseModel, Field


class AlternativeFix(BaseModel):
    title: str
    location: str
    confidence: float


class FixRecommendation(BaseModel):
    recommendation_id: str
    cluster_id: str
    priority: str
    title: str
    root_cause: str
    location: str
    confidence: float
    prompt: str
    patch_preview: str
    verification_steps: list[str] = Field(default_factory=list)
    alternatives: list[AlternativeFix] = Field(default_factory=list)
