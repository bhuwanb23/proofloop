"""Failure taxonomy for Stage 4.1.

The four MVP failure types. Every classified failure belongs to exactly one.
"""

from __future__ import annotations

from backend.core.taxonomy import FailureType, GapType

GAP_TO_FAILURE_TYPE: dict[str, FailureType] = {
    "MissingArtifact": FailureType.MISSING_ARTIFACT,
    "WrongArtifact": FailureType.WRONG_ARTIFACT,
    "PartialCompletion": FailureType.PARTIAL_COMPLETION,
    "PolicyMismatch": FailureType.POLICY_MISMATCH,
    "StateDrift": FailureType.STATE_DRIFT,
    "StaleArtifact": FailureType.STALE_ARTIFACT,
}

FAILURE_TYPE_DESCRIPTIONS: dict[FailureType, str] = {
    FailureType.MISSING_ARTIFACT: "Agent claimed something happened; reality contains no evidence.",
    FailureType.WRONG_ARTIFACT: "Evidence exists, but it is not what was claimed.",
    FailureType.PARTIAL_COMPLETION: "Some work happened; not enough work happened.",
    FailureType.POLICY_MISMATCH: "The claim conflicts with the active policy rules or decision.",
    FailureType.STATE_DRIFT: "The reality the claim described has since moved or reverted.",
    FailureType.STALE_ARTIFACT: "The claim was built on an outdated version of reality.",
}

FAILURE_TYPE_DEFAULT_SEVERITY: dict[FailureType, str] = {
    FailureType.MISSING_ARTIFACT: "Critical",
    FailureType.WRONG_ARTIFACT: "High",
    FailureType.PARTIAL_COMPLETION: "Medium",
    FailureType.POLICY_MISMATCH: "Critical",
    FailureType.STATE_DRIFT: "High",
    FailureType.STALE_ARTIFACT: "Critical",
}


def failure_type_for_gap(gap: str | None) -> FailureType:
    if gap is None:
        return FailureType.MISSING_ARTIFACT
    return GAP_TO_FAILURE_TYPE.get(gap, FailureType.MISSING_ARTIFACT)


def gap_type_from_str(gap: str | None) -> GapType | None:
    if gap is None:
        return None
    for gt in GapType:
        if gt.value == gap.lower() or gt.value == gap:
            return gt
    return None
