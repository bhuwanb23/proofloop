"""Fix recommendation models (Stage 5.2)."""

from __future__ import annotations

from pydantic import BaseModel, Field


class AlternativeFix(BaseModel):
    title: str
    location: str
    confidence: float


class FixLocation(BaseModel):
    location: str
    confidence: float
    reason: str


class FixRecommendation(BaseModel):
    recommendation_id: str
    cluster_id: str
    priority: str
    strategy: str = "Code Fix"
    title: str
    root_cause: str
    location: str
    location_confidence: float = 0.0
    confidence: float
    confidence_band: str = "High"
    definitive: bool = True
    label: str = "Recommended Fix"
    prompt: str
    patch_preview: str
    patch_label: str = "Suggested Patch (Not Verified) - Review Before Applying"
    verification_steps: list[str] = Field(default_factory=list)
    alternatives: list[AlternativeFix] = Field(default_factory=list)
    locations: list[FixLocation] = Field(default_factory=list)
    implementation_risk: str = "Low"
    blast_radius: str = "Limited"
    estimated_effort: str = "15 minutes"
