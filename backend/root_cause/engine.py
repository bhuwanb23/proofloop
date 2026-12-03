"""Root cause generator (Stage 5.1)."""

from __future__ import annotations

import hashlib

from backend.clustering.models import FailureCluster
from backend.evidence_builder.models import EvidencePacket
from backend.failure_intelligence.models import ClassifiedFailure
from backend.root_cause.analyzer import analyze_pattern
from backend.root_cause.descriptions import build_description
from backend.root_cause.models import RootCauseCandidate, RootCauseReport
from backend.root_cause.ranking import rank_candidates
from backend.root_cause.taxonomy import category_for, confidence_for

ALTERNATIVES: dict[str, list[tuple[str, str, float]]] = {
    "STALE_POLICY": [
        ("VersionDrift", "Policy cache stale", 0.98),
        ("Configuration", "Version pinning", 0.72),
        ("Configuration", "Deployment error", 0.61),
    ],
    "MISSING_ARTIFACT": [
        ("MissingIntegration", "Operation did not execute or failed before persistence", 0.94),
        ("StateSync", "Persistence layer unavailable", 0.70),
    ],
    "WRONG_FILE": [
        ("ImplementationError", "Incorrect file targeting", 0.96),
        ("ImplementationError", "Path resolution bug", 0.75),
    ],
    "MISSING_CODE_CHANGE": [
        ("ImplementationError", "Claimed fix has no corresponding code change", 0.99),
        ("Configuration", "Repository range misconfigured", 0.60),
    ],
    "NOTIFICATION_NOT_FOUND": [
        ("MissingIntegration", "Notification never delivered", 0.98),
        ("StateSync", "Delivery log not flushed", 0.70),
    ],
    "DELIVERY_STATUS_IGNORED": [
        ("MissingIntegration", "Delivery status not checked", 0.96),
        ("StateSync", "Notification marked sent before delivery", 0.74),
    ],
    "NOTIFICATION_PENDING": [
        ("StateSync", "Notification pending but reported sent", 0.93),
    ],
}


def _candidates(reason_code: str | None, category: str, confidence: float) -> list[RootCauseCandidate]:
    alts = ALTERNATIVES.get(
        reason_code or "",
        [(category, "Likely cause identified", confidence), ("Configuration", "Configuration review required", 0.45)],
    )
    result: list[RootCauseCandidate] = []
    for cat, desc, score in alts:
        result.append(RootCauseCandidate(category=cat, description=desc, score=score))
    # Ensure primary first.
    result.sort(key=lambda c: -c.score)
    return result


def _confidence_band(confidence: float) -> str:
    if confidence >= 0.90:
        return "Very High"
    if confidence >= 0.75:
        return "High"
    if confidence >= 0.60:
        return "Medium"
    return "Low"


class RootCauseGenerator:
    def generate(
        self,
        cluster: FailureCluster,
        evidence: EvidencePacket | None = None,
        failure: ClassifiedFailure | None = None,
    ) -> RootCauseReport:
        reason = cluster.reason_code or (failure.reason_code if failure else None)
        category = category_for(reason, cluster.source)
        confidence = confidence_for(reason)
        description = build_description(cluster, failure, evidence)

        candidates = _candidates(reason, category, confidence)
        # Align primary candidate description with generated description.
        if candidates:
            candidates[0].description = description
            candidates[0].category = category
            candidates[0].score = confidence
        candidates = rank_candidates(candidates)

        analyze_pattern(cluster, evidence)

        trail: list[str] = []
        trail.append(f"Observed: {cluster.failure_count} failures.")
        trail.append(f"Observed: {cluster.affected_entities} affected entities.")
        if reason:
            trail.append(f"Observed: reason code {reason}.")
        if evidence is not None:
            if evidence.diff.expected is not None:
                trail.append(f"Observed: expected {evidence.diff.expected}.")
            if evidence.diff.actual is not None:
                trail.append(f"Observed: actual {evidence.diff.actual}.")
        trail.append(f"Conclusion: {description}")

        evidence_summary = ""
        if evidence is not None:
            evidence_summary = evidence.summary

        rc_id = "rc_" + hashlib.sha1(cluster.cluster_id.encode()).hexdigest()[:12]

        definitive = confidence >= 0.60
        label = "Root Cause" if definitive else "Possible Cause"

        return RootCauseReport(
            root_cause_id=rc_id,
            cluster_id=cluster.cluster_id,
            category=category,
            description=description,
            confidence=confidence,
            confidence_band=_confidence_band(confidence),
            definitive=definitive,
            label=label,
            evidence_summary=evidence_summary,
            investigation_trail=trail,
            candidates=candidates,
        )
