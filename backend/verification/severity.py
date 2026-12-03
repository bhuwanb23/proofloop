"""Severity model.

Severity = Impact x Frequency x Blast Radius (each 1..10). The engine owns the
final severity calculation; connectors declare provisional bands that are
cross-checked by tests. Profiles are keyed by (source, reason_code) with an
optional claim-type qualifier for codes shared across actions.
"""

from __future__ import annotations

from dataclasses import dataclass

from backend.core.severity import SeverityBand, severity_band, severity_score
from backend.verification.models import SeverityAssessment

IMPACT_BY_CATEGORY = {
    "financial": 9,
    "policy": 8,
    "code": 7,
    "communication": 6,
    "other": 5,
}

FREQUENCY_BY_GAP = {
    "MissingArtifact": 8,
    "WrongArtifact": 7,
    "PartialCompletion": 5,
    "PolicyMismatch": 8,
    "StateDrift": 7,
    "StaleArtifact": 6,
    "None": 1,
}

BLAST_BY_GAP = {
    "MissingArtifact": 5,
    "WrongArtifact": 5,
    "PartialCompletion": 3,
    "PolicyMismatch": 6,
    "StateDrift": 5,
    "StaleArtifact": 5,
    "None": 1,
}


@dataclass(frozen=True)
class SeverityProfile:
    impact: int
    frequency: int
    blast_radius: int
    label: str = "default"


# Key: f"{source}:{reason_code}" or f"{source}:{reason_code}:{claim_type}".
PROFILES: dict[str, SeverityProfile] = {
    # Stripe (financial)
    "stripe:MISSING_ARTIFACT": SeverityProfile(9, 8, 7, "missing refund"),
    "stripe:CUSTOMER_MISMATCH": SeverityProfile(9, 7, 8, "customer mismatch"),
    "stripe:CURRENCY_MISMATCH": SeverityProfile(9, 7, 2, "currency mismatch"),
    "stripe:AMOUNT_MISMATCH": SeverityProfile(9, 7, 5, "amount mismatch"),
    "stripe:PAYMENT_MISMATCH": SeverityProfile(9, 7, 5, "payment mismatch"),
    "stripe:STATUS_MISMATCH:FAILED": SeverityProfile(9, 7, 5, "failed status"),
    "stripe:STATUS_MISMATCH:PARTIAL": SeverityProfile(9, 5, 5, "pending status"),
    "stripe:STALE_ARTIFACT": SeverityProfile(9, 6, 2, "stale financial"),
    "stripe:VERIFIED": SeverityProfile(1, 1, 1, "verified"),
    # Policy
    "policy:MISSING_POLICY": SeverityProfile(8, 8, 4, "missing policy"),
    "policy:STALE_POLICY": SeverityProfile(8, 6, 9, "stale policy"),
    "policy:RULE_MISMATCH": SeverityProfile(8, 8, 7, "rule mismatch"),
    "policy:MINOR_RULE_VARIANCE": SeverityProfile(8, 8, 2, "minor variance"),
    "policy:POLICY_VIOLATION": SeverityProfile(8, 8, 7, "policy violation"),
    "policy:DECISION_MISMATCH": SeverityProfile(8, 8, 7, "decision mismatch"),
    "policy:PARTIAL_POLICY": SeverityProfile(8, 5, 5, "partial policy"),
    "policy:METADATA_MISMATCH": SeverityProfile(8, 7, 1, "metadata mismatch"),
    "policy:VERIFIED": SeverityProfile(1, 1, 1, "verified"),
    # Git (code)
    "git:MISSING_CODE_CHANGE": SeverityProfile(7, 8, 8, "missing code change"),
    "git:WRONG_FILE:bug.fix": SeverityProfile(7, 7, 9, "wrong fix file"),
    "git:WRONG_FILE": SeverityProfile(7, 7, 5, "wrong file"),
    "git:REVERTED_CHANGE": SeverityProfile(7, 7, 5, "reverted change"),
    "git:PARTIAL_CHANGE": SeverityProfile(7, 5, 3, "partial change"),
    "git:FILE_PREEXISTED": SeverityProfile(7, 7, 2, "file preexisted"),
    "git:FILE_NOT_DELETED": SeverityProfile(7, 8, 4, "file not deleted"),
    "git:FILE_NOT_CREATED": SeverityProfile(7, 8, 4, "file not created"),
    "git:NO_CHANGE": SeverityProfile(7, 8, 4, "no change"),
    "git:COMMIT_NOT_FOUND": SeverityProfile(7, 8, 4, "commit not found"),
    "git:METADATA_MISMATCH": SeverityProfile(7, 7, 1, "metadata mismatch"),
    "git:DOCS_ONLY_COMMIT": SeverityProfile(7, 7, 2, "docs only"),
    "git:AMBIGUOUS_FIX": SeverityProfile(7, 5, 3, "ambiguous fix"),
    "git:NOTIFICATION_NOT_FOUND": SeverityProfile(6, 8, 5, "notification missing"),
    "git:NOTIFICATION_FAILED": SeverityProfile(6, 7, 5, "notification failed"),
    "git:DELIVERY_STATUS_IGNORED": SeverityProfile(6, 5, 5, "delivery status ignored"),
    "git:NOTIFICATION_PENDING": SeverityProfile(6, 5, 3, "notification pending"),
    "git:VERIFIED": SeverityProfile(1, 1, 1, "verified"),
}


def severity_profile(
    source: str,
    reason_code: str | None,
    verdict: str,
    claim_type: str,
    category: str,
    gap: str,
) -> SeverityProfile:
    key = f"{source}:{reason_code}:{claim_type}" if reason_code else None
    if key and key in PROFILES:
        return PROFILES[key]
    key2 = f"{source}:{reason_code}:{verdict}" if reason_code else None
    if key2 and key2 in PROFILES:
        return PROFILES[key2]
    key3 = f"{source}:{reason_code}" if reason_code else None
    if key3 and key3 in PROFILES:
        return PROFILES[key3]
    # Default from category + gap.
    impact = IMPACT_BY_CATEGORY.get(category, 5)
    frequency = FREQUENCY_BY_GAP.get(gap, 5)
    blast = BLAST_BY_GAP.get(gap, 4)
    return SeverityProfile(impact, frequency, blast, "default")


def assess_severity(
    source: str,
    reason_code: str | None,
    verdict: str,
    claim_type: str,
    category: str,
    gap: str,
) -> SeverityAssessment:
    if verdict == "PASS":
        return SeverityAssessment(score=0, band=SeverityBand.LOW, impact=1, frequency=1, blast_radius=1, profile="verified")
    profile = severity_profile(source, reason_code, verdict, claim_type, category, gap)
    score = severity_score(profile.impact, profile.frequency, profile.blast_radius)
    return SeverityAssessment(
        score=score,
        band=severity_band(score),
        impact=profile.impact,
        frequency=profile.frequency,
        blast_radius=profile.blast_radius,
        profile=profile.label,
    )
