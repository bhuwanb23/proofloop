"""Impact scoring.

Impact measures the damage a failure causes. Higher = more damaging.
"""

from __future__ import annotations

from backend.failure_intelligence.models import ClassifiedFailure

# Impact by (failure_type, source) with reason_code overrides.
IMPACT_BY_KEY: dict[tuple[str, str], int] = {
    ("STALE_ARTIFACT", "policy"): 10,
    ("POLICY_MISMATCH", "policy"): 10,
    ("MISSING_ARTIFACT", "stripe"): 9,
    ("WRONG_ARTIFACT", "stripe"): 9,
    ("PARTIAL_COMPLETION", "stripe"): 8,
    ("MISSING_ARTIFACT", "git"): 5,
    ("WRONG_ARTIFACT", "git"): 5,
    ("PARTIAL_COMPLETION", "git"): 5,
    ("MISSING_ARTIFACT", "policy"): 8,
}

REASON_IMPACT_OVERRIDES: dict[str, int] = {
    "CUSTOMER_MISMATCH": 10,
    "POLICY_VIOLATION": 10,
    "DECISION_MISMATCH": 10,
    "STALE_POLICY": 10,
    "METADATA_MISMATCH": 2,
    "FILE_PREEXISTED": 2,
    "NOTIFICATION_PENDING": 6,
}

IMPACT_TYPE_BY_KEY: dict[tuple[str, str], str] = {
    ("STALE_ARTIFACT", "policy"): "customer harm",
    ("POLICY_MISMATCH", "policy"): "customer harm",
    ("MISSING_ARTIFACT", "stripe"): "financial loss",
    ("WRONG_ARTIFACT", "stripe"): "financial loss",
    ("PARTIAL_COMPLETION", "stripe"): "trust damage",
    ("MISSING_ARTIFACT", "git"): "engineering impact",
    ("WRONG_ARTIFACT", "git"): "engineering impact",
}


def impact_score(failure: ClassifiedFailure) -> tuple[int, str]:
    if failure.reason_code in REASON_IMPACT_OVERRIDES:
        code = failure.reason_code
        score = REASON_IMPACT_OVERRIDES[code]
        impact_type = "customer harm" if score >= 10 else ("financial loss" if score >= 9 else ("trust damage" if score >= 8 else ("engineering impact" if score >= 5 else "cosmetic")))
        return score, impact_type
    key = (failure.failure_type.value, failure.source)
    score = IMPACT_BY_KEY.get(key, 5)
    impact_type = IMPACT_TYPE_BY_KEY.get(key, "engineering impact")
    if score >= 10:
        impact_type = "customer harm"
    elif score >= 9:
        impact_type = "financial loss"
    elif score >= 8:
        impact_type = "trust damage"
    elif score >= 5:
        impact_type = "engineering impact"
    else:
        impact_type = "cosmetic"
    return score, impact_type
