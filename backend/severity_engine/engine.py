"""Severity engine (Stage 4.2)."""

from __future__ import annotations

from collections.abc import Iterable

from backend.core.severity import SeverityBand
from backend.failure_intelligence.models import ClassifiedFailure
from backend.severity_engine.frequency import frequency_score
from backend.severity_engine.impact import impact_score
from backend.severity_engine.models import PrioritizedFailure, SeverityResult
from backend.severity_engine.radius import radius_score


def business_band(score: int) -> SeverityBand:
    if score >= 500:
        return SeverityBand.CRITICAL
    if score >= 200:
        return SeverityBand.HIGH
    if score >= 50:
        return SeverityBand.MEDIUM
    return SeverityBand.LOW


def priority_label(band: SeverityBand) -> str:
    return {
        SeverityBand.CRITICAL: "Fix Immediately",
        SeverityBand.HIGH: "Fix This Sprint",
        SeverityBand.MEDIUM: "Monitor",
        SeverityBand.LOW: "Informational",
    }.get(band, "Informational")


def business_narrative(failure: ClassifiedFailure, impact: int, impact_type: str, radius: int, frequency: int, score: int, band: SeverityBand, affected_count: int, occurrence_count: int) -> str:
    affected = affected_count
    parts = [f"{failure.failure_type.value.replace('_', ' ').title()} detected."]
    if affected and affected > 1:
        parts.append(f"{affected} customers affected.")
    parts.append(f"Estimated impact: {impact_type}.")
    parts.append(f"Severity score: {score} ({band.value}).")
    parts.append(priority_label(band) + ".")
    return " ".join(parts)


class SeverityEngine:
    """Business impact prioritization."""

    def assess(
        self,
        failure: ClassifiedFailure,
        affected_count: int = 1,
        occurrence_count: int = 1,
    ) -> SeverityResult:
        impact, impact_type = impact_score(failure)
        radius = radius_score(affected_count)
        frequency = frequency_score(occurrence_count)
        score = impact * radius * frequency
        band = business_band(score)
        narrative = business_narrative(
            failure, impact, impact_type, radius, frequency, score, band, affected_count, occurrence_count
        )
        return SeverityResult(
            impact=impact,
            impact_type=impact_type,
            radius=radius,
            frequency=frequency,
            severity_score=score,
            severity=band,
            priority=priority_label(band),
            narrative=narrative,
        )

    def assess_all(
        self,
        failures: Iterable[ClassifiedFailure],
        affected_count: int = 1,
        occurrence_count: int = 1,
        affected_counts: dict[str, int] | None = None,
        occurrence_counts: dict[str, int] | None = None,
    ) -> list[PrioritizedFailure]:
        result: list[PrioritizedFailure] = []
        for failure in failures:
            ac = (affected_counts or {}).get(failure.grouping_key or failure.failure_id, affected_count)
            oc = (occurrence_counts or {}).get(failure.grouping_key or failure.failure_id, occurrence_count)
            # Fall back to affected_count_hint.
            if affected_counts is None and failure.affected_count_hint is not None:
                ac = failure.affected_count_hint
            severity = self.assess(failure, affected_count=ac, occurrence_count=oc)
            result.append(PrioritizedFailure(failure=failure, severity=severity))
        result.sort(key=lambda item: -item.severity.severity_score)
        return result

    def prioritize(self, failures: Iterable[ClassifiedFailure], **kwargs) -> list[PrioritizedFailure]:
        return self.assess_all(failures, **kwargs)
