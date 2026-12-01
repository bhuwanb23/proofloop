"""Evidence builder models (Stage 4.4)."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ClaimEvidence(BaseModel):
    statement: str
    source: str = "agent"


class ArtifactEvidence(BaseModel):
    artifact_type: str
    status: str = "unknown"
    details: dict[str, Any] = Field(default_factory=dict)


class DiffEvidence(BaseModel):
    diff_type: str
    expected: Any = None
    actual: Any = None
    difference: str = ""


class EvidenceLevels(BaseModel):
    executive: str = ""
    engineer: str = ""
    raw: str = ""


class EvidencePacket(BaseModel):
    evidence_id: str
    cluster_id: str
    claim: ClaimEvidence
    artifact: ArtifactEvidence
    diff: DiffEvidence
    summary: str
    confidence: float = 0.0
    levels: EvidenceLevels = Field(default_factory=EvidenceLevels)
    evidence: list[dict[str, Any]] = Field(default_factory=list)
    failure_count: int = 0
    affected_entities: int = 0
