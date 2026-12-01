"""Taxonomy unit tests."""

from __future__ import annotations

from backend.core.taxonomy import (
    GAP_TO_FAILURE,
    ClaimType,
    FailureType,
    GapType,
    VerificationStatus,
)


def test_six_failure_types() -> None:
    assert len(FailureType) == 6
    assert {t.value for t in FailureType} == {
        "MISSING_ARTIFACT",
        "WRONG_ARTIFACT",
        "PARTIAL_COMPLETION",
        "POLICY_MISMATCH",
        "STATE_DRIFT",
        "STALE_ARTIFACT",
    }


def test_five_statuses() -> None:
    assert len(VerificationStatus) == 5


def test_every_gap_maps_to_failure() -> None:
    for gap in GapType:
        if gap is GapType.NONE:
            continue
        assert gap in GAP_TO_FAILURE


def test_claim_types() -> None:
    assert {c.value for c in ClaimType} == {
        "refund",
        "notification",
        "file_change",
        "policy_apply",
        "other",
    }
