"""Cause ranking for Stage 5.1."""

from __future__ import annotations

from backend.root_cause.models import RootCauseCandidate


def rank_candidates(candidates: list[RootCauseCandidate]) -> list[RootCauseCandidate]:
    return sorted(candidates, key=lambda c: -c.score)
