"""Confidence model.

Confidence is a property of the evidence, not of the verdict. It is aggregated
conservatively: the weakest piece of evidence governs.
"""

from __future__ import annotations

from backend.verification.models import ConfidenceLevel

# Evidence-quality anchors (spec).
CONFIDENCE_ANCHORS = {
    ConfidenceLevel.DIRECT: 0.99,
    ConfidenceLevel.STRONG: 0.90,
    ConfidenceLevel.PARTIAL: 0.75,
    ConfidenceLevel.AMBIGUOUS: 0.50,
    ConfidenceLevel.UNKNOWN: 0.40,
}


def confidence_level(value: float) -> ConfidenceLevel:
    if value >= 0.95:
        return ConfidenceLevel.DIRECT
    if value >= 0.85:
        return ConfidenceLevel.STRONG
    if value >= 0.70:
        return ConfidenceLevel.PARTIAL
    if value >= 0.50:
        return ConfidenceLevel.AMBIGUOUS
    return ConfidenceLevel.UNKNOWN


def aggregate_confidence(values: list[float]) -> float:
    if not values:
        return 0.0
    return round(min(float(v) for v in values), 2)
