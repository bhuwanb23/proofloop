"""Policy connector — verifies policy version and rule claims.

Implemented in Stage 3.5. Reads versioned markdown policy docs.
"""

from __future__ import annotations

from backend.connectors.base import ArtifactConnector
from backend.core.taxonomy import ClaimType, GapType, VerificationStatus
from backend.models.entities import Artifact, Claim, VerificationResult


class PolicyConnector(ArtifactConnector):
    source = "policy"

    def supports(self, claim: Claim) -> bool:
        return claim.claim_type == ClaimType.POLICY_APPLY

    def fetch(self, claim: Claim) -> Artifact | None:
        raise NotImplementedError("Policy fetch lands in Stage 3.5")

    def normalize(self, artifact: Artifact) -> dict:
        raise NotImplementedError("Policy normalization lands in Stage 3.5")

    def verify(self, claim: Claim, artifact: Artifact | None) -> VerificationResult:
        return VerificationResult(
            run_id=claim.run_id,
            claim_id=claim.claim_id,
            artifact_id=artifact.artifact_id if artifact else None,
            status=VerificationStatus.UNKNOWN,
            gap_type=GapType.NONE,
            reason="Policy verification not implemented yet (Stage 3.5).",
            evidence=[],
        )
