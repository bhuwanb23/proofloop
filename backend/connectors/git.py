"""Git connector — verifies code-change and notification claims.

Implemented in Stage 3.6. Reads a local git fixture read-only.
"""

from __future__ import annotations

from backend.connectors.base import ArtifactConnector
from backend.core.taxonomy import ClaimType, GapType, VerificationStatus
from backend.models.entities import Artifact, Claim, VerificationResult


class GitConnector(ArtifactConnector):
    source = "git"

    def supports(self, claim: Claim) -> bool:
        return claim.claim_type in {ClaimType.FILE_CHANGE, ClaimType.NOTIFICATION}

    def fetch(self, claim: Claim) -> Artifact | None:
        raise NotImplementedError("Git fetch lands in Stage 3.6")

    def normalize(self, artifact: Artifact) -> dict:
        raise NotImplementedError("Git normalization lands in Stage 3.6")

    def verify(self, claim: Claim, artifact: Artifact | None) -> VerificationResult:
        return VerificationResult(
            run_id=claim.run_id,
            claim_id=claim.claim_id,
            artifact_id=artifact.artifact_id if artifact else None,
            status=VerificationStatus.UNKNOWN,
            gap_type=GapType.NONE,
            reason="Git verification not implemented yet (Stage 3.6).",
            evidence=[],
        )
