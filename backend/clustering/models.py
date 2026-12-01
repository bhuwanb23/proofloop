"""Failure clustering models (Stage 4.3)."""

from __future__ import annotations

from pydantic import BaseModel, Field

from backend.core.severity import SeverityBand
from backend.core.taxonomy import FailureType


class FailureCluster(BaseModel):
    cluster_id: str
    name: str
    failure_type: FailureType
    source: str = ""
    reason_code: str | None = None
    grouping_key: str | None = None
    failure_count: int = 0
    severity: SeverityBand
    severity_score: int = 0
    affected_entities: int = 0
    root_cause: str = ""
    first_seen: str | None = None
    last_seen: str | None = None
    examples: list[str] = Field(default_factory=list)
    member_failure_ids: list[str] = Field(default_factory=list)
