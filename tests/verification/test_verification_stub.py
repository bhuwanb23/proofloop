"""Verification engine placeholder tests (Stage 3.1)."""

from __future__ import annotations

from backend.core.taxonomy import ClaimType, VerificationStatus
from backend.core.verification import VerificationEngine
from backend.models.entities import Claim


def test_stub_returns_unknown_without_artifact() -> None:
    claim = Claim(run_id="r-1", text="I've refunded $50.", claim_type=ClaimType.REFUND)
    result = VerificationEngine().verify(claim, None)
    assert result.status == VerificationStatus.UNKNOWN
    assert result.claim_id == claim.claim_id
    assert "Stage 3.7" in result.reason
