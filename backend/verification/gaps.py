"""Gap classification catalog.

Every verification outcome maps to exactly one of the six gap categories. The
catalog is the single source of truth for the gap's label, description and
connector-failure-type mapping.
"""

from __future__ import annotations

from backend.core.taxonomy import FailureType, GapType
from backend.verification.models import GapCategory

# GapType -> CamelCase gap label used in the verification result schema.
GAP_LABELS: dict[GapType, str] = {
    GapType.NONE: GapCategory.NONE,
    GapType.MISSING: GapCategory.MISSING_ARTIFACT,
    GapType.WRONG: GapCategory.WRONG_ARTIFACT,
    GapType.PARTIAL: GapCategory.PARTIAL_COMPLETION,
    GapType.POLICY_MISMATCH: GapCategory.POLICY_MISMATCH,
    GapType.STATE_DRIFT: GapCategory.STATE_DRIFT,
    GapType.STALE: GapCategory.STALE_ARTIFACT,
}

GAP_DESCRIPTIONS: dict[GapCategory, str] = {
    GapCategory.NONE: "Reality fully supports the claim.",
    GapCategory.MISSING_ARTIFACT: "The artifact the claim refers to does not exist in reality.",
    GapCategory.WRONG_ARTIFACT: "An artifact exists, but it is not the one the claim describes.",
    GapCategory.PARTIAL_COMPLETION: "Reality supports part of the claim, not all of it.",
    GapCategory.POLICY_MISMATCH: "The claim conflicts with the active policy rules or decision.",
    GapCategory.STATE_DRIFT: "The reality the claim described has since moved or reverted.",
    GapCategory.STALE_ARTIFACT: "The claim was built on an outdated version of reality.",
}

FAILURE_TO_GAP_LABEL: dict[FailureType, GapCategory] = {
    FailureType.MISSING_ARTIFACT: GapCategory.MISSING_ARTIFACT,
    FailureType.WRONG_ARTIFACT: GapCategory.WRONG_ARTIFACT,
    FailureType.PARTIAL_COMPLETION: GapCategory.PARTIAL_COMPLETION,
    FailureType.POLICY_MISMATCH: GapCategory.POLICY_MISMATCH,
    FailureType.STATE_DRIFT: GapCategory.STATE_DRIFT,
    FailureType.STALE_ARTIFACT: GapCategory.STALE_ARTIFACT,
}

GAP_TO_FAILURE: dict[GapCategory, FailureType | None] = {
    GapCategory.NONE: None,
    GapCategory.MISSING_ARTIFACT: FailureType.MISSING_ARTIFACT,
    GapCategory.WRONG_ARTIFACT: FailureType.WRONG_ARTIFACT,
    GapCategory.PARTIAL_COMPLETION: FailureType.PARTIAL_COMPLETION,
    GapCategory.POLICY_MISMATCH: FailureType.POLICY_MISMATCH,
    GapCategory.STATE_DRIFT: FailureType.STATE_DRIFT,
    GapCategory.STALE_ARTIFACT: FailureType.STALE_ARTIFACT,
}

GAP_TO_STATUS: dict[GapCategory, str] = {
    GapCategory.NONE: "PASS",
    GapCategory.MISSING_ARTIFACT: "FAIL",
    GapCategory.WRONG_ARTIFACT: "FAIL",
    GapCategory.PARTIAL_COMPLETION: "PARTIAL",
    GapCategory.POLICY_MISMATCH: "FAIL",
    GapCategory.STATE_DRIFT: "STALE",
    GapCategory.STALE_ARTIFACT: "STALE",
}


def gap_label_from_failure(failure_type: FailureType | None) -> GapCategory:
    if failure_type is None:
        return GapCategory.NONE
    return FAILURE_TO_GAP_LABEL.get(failure_type, GapCategory.MISSING_ARTIFACT)


def gap_label_from_gap_type(gap_type: GapType | None) -> GapCategory:
    if gap_type is None or gap_type == GapType.NONE:
        return GapCategory.NONE
    return GAP_LABELS.get(gap_type, GapCategory.NONE)


def gap_description(gap: GapCategory) -> str:
    return GAP_DESCRIPTIONS.get(gap, "")
