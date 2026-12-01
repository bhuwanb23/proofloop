"""Stripe connector — verifies refund, charge, and payment claims.

Implemented in Stage 3.4. Reads Stripe in test mode only.
"""

from __future__ import annotations

from backend.connectors.base import ArtifactConnector
from backend.core.taxonomy import ClaimType, GapType, VerificationStatus
from backend.models.entities import Artifact, Claim, VerificationResult


class StripeConnector(ArtifactConnector):
    source = "stripe"

    def supports(self, claim: Claim) -> bool:
        return claim.claim_type == ClaimType.REFUND

    def fetch(self, claim: Claim) -> Artifact | None:
        raise NotImplementedError("Stripe fetch lands in Stage 3.4")

    def normalize(self, artifact: Artifact) -> dict:
        raise NotImplementedError("Stripe normalization lands in Stage 3.4")

    def verify(self, claim: Claim, artifact: Artifact | None) -> VerificationResult:
        return VerificationResult(
            run_id=claim.run_id,
            claim_id=claim.claim_id,
            artifact_id=artifact.artifact_id if artifact else None,
            status=VerificationStatus.UNKNOWN,
            gap_type=GapType.NONE,
            reason="Stripe verification not implemented yet (Stage 3.4).",
            evidence=[],
        )
