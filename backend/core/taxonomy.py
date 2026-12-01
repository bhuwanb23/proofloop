"""Canonical failure taxonomy and verification statuses."""

from __future__ import annotations

from enum import StrEnum


class VerificationStatus(StrEnum):
    """Outcome of comparing a claim against reality."""

    VERIFIED = "VERIFIED"
    FAILED = "FAILED"
    PARTIAL = "PARTIAL"
    STALE = "STALE"
    UNKNOWN = "UNKNOWN"


class FailureType(StrEnum):
    """Canonical 6-type failure taxonomy (locked in Define Final)."""

    MISSING_ARTIFACT = "MISSING_ARTIFACT"
    WRONG_ARTIFACT = "WRONG_ARTIFACT"
    PARTIAL_COMPLETION = "PARTIAL_COMPLETION"
    POLICY_MISMATCH = "POLICY_MISMATCH"
    STATE_DRIFT = "STATE_DRIFT"
    STALE_ARTIFACT = "STALE_ARTIFACT"


class GapType(StrEnum):
    """Granular gap types used by the verification engine."""

    NONE = "none"
    MISSING = "missing"
    WRONG = "wrong"
    PARTIAL = "partial"
    POLICY_MISMATCH = "policy_mismatch"
    STATE_DRIFT = "state_drift"
    STALE = "stale"


class ClaimType(StrEnum):
    """Structured claim categories."""

    REFUND = "refund"
    NOTIFICATION = "notification"
    FILE_CHANGE = "file_change"
    POLICY_APPLY = "policy_apply"
    OTHER = "other"


GAP_TO_FAILURE: dict[GapType, FailureType] = {
    GapType.MISSING: FailureType.MISSING_ARTIFACT,
    GapType.WRONG: FailureType.WRONG_ARTIFACT,
    GapType.PARTIAL: FailureType.PARTIAL_COMPLETION,
    GapType.POLICY_MISMATCH: FailureType.POLICY_MISMATCH,
    GapType.STATE_DRIFT: FailureType.STATE_DRIFT,
    GapType.STALE: FailureType.STALE_ARTIFACT,
}
