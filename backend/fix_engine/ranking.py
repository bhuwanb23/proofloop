"""Recommendation ranking for Stage 5.2."""

from __future__ import annotations

from backend.fix_engine.models import AlternativeFix


def rank_alternatives(alternatives: list[AlternativeFix]) -> list[AlternativeFix]:
    return sorted(alternatives, key=lambda a: -a.confidence)
