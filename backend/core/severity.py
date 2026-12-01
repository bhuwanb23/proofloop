"""Deterministic severity scoring.

Severity Score = Impact x Frequency x Blast Radius (each 1-10).
"""

from __future__ import annotations

from enum import StrEnum


class SeverityBand(StrEnum):
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


MIN_FACTOR = 1
MAX_FACTOR = 10

CRITICAL_THRESHOLD = 400
HIGH_THRESHOLD = 200
MEDIUM_THRESHOLD = 80


def _validate_factor(name: str, value: int) -> None:
    if not MIN_FACTOR <= value <= MAX_FACTOR:
        raise ValueError(f"{name} must be between {MIN_FACTOR} and {MAX_FACTOR}, got {value}")


def severity_score(impact: int, frequency: int, blast_radius: int) -> int:
    """Return the deterministic severity score (1..1000)."""
    _validate_factor("impact", impact)
    _validate_factor("frequency", frequency)
    _validate_factor("blast_radius", blast_radius)
    return impact * frequency * blast_radius


def severity_band(score: int) -> SeverityBand:
    """Map a numeric score to a severity band."""
    if score >= CRITICAL_THRESHOLD:
        return SeverityBand.CRITICAL
    if score >= HIGH_THRESHOLD:
        return SeverityBand.HIGH
    if score >= MEDIUM_THRESHOLD:
        return SeverityBand.MEDIUM
    return SeverityBand.LOW
