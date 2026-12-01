"""Verification engine.

Stage 3.1 ships the interface only. The deterministic comparison logic lands in
Stage 3.7; until then every comparison returns UNKNOWN with an explicit reason.
"""

from __future__ import annotations

from backend.core.taxonomy import GapType, VerificationStatus
from backend.models.entities import Artifact, Claim, VerificationResult


class VerificationEngine:
    """Deterministic claim-vs-artifact comparison (interface)."""

    def verify(self, claim: Claim, artifact: Artifact | None) -> VerificationResult:
        """Compare a claim against an artifact.

        NOTE: placeholder until Stage 3.7. Never calls an LLM.
        """
        return VerificationResult(
            run_id=claim.run_id,
            claim_id=claim.claim_id,
            artifact_id=artifact.artifact_id if artifact else None,
            status=VerificationStatus.UNKNOWN,
            gap_type=GapType.NONE,
            score=0.0,
            reason="Verification engine not implemented yet (Stage 3.7).",
            evidence=[],
        )
