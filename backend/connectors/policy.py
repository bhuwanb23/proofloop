"""Policy connector (fixture-backed).

Verifies policy version and rule claims against the active policy document.
Stage 3.5 adds full rule parsing; the contract stays identical.
"""

from __future__ import annotations

from backend.claim_intelligence.ontology import ClaimAction
from backend.claim_intelligence.schema import StructuredClaim
from backend.connectors.base import ArtifactConnector
from backend.connectors.fixtures import parse_front_matter, read_text
from backend.connectors.schema import ConnectorResult, NormalizedArtifact, RawEvidence
from backend.core.taxonomy import FailureType, VerificationStatus

ACTIVE_POLICY = "policies/policy_v4.md"

POLICY_ACTIONS = {
    ClaimAction.POLICY_VALIDATE.value,
    ClaimAction.POLICY_APPLY.value,
    ClaimAction.POLICY_CHECK.value,
}


class PolicyConnector(ArtifactConnector):
    source = "policy"

    def __init__(self, fixtures_root: str | None = None) -> None:
        self.fixtures_root = fixtures_root

    def supports(self, claim: StructuredClaim) -> bool:
        return claim.claim_type in POLICY_ACTIONS

    def fetch(self, claim: StructuredClaim) -> RawEvidence | None:
        text = read_text(self.fixtures_root, ACTIVE_POLICY)
        if text is None:
            return None
        return RawEvidence(source=self.source, ref=ACTIVE_POLICY, payload={"text": text})

    def normalize(
        self, raw: RawEvidence, claim: StructuredClaim
    ) -> NormalizedArtifact | None:
        text = raw.payload.get("text") if isinstance(raw.payload, dict) else None
        if not isinstance(text, str):
            return None
        front = parse_front_matter(text)
        version = front.get("version", "unknown")
        window = front.get("refund_window_days")
        try:
            window_days = int(window) if window is not None else None
        except (TypeError, ValueError):
            window_days = None
        return NormalizedArtifact(
            artifact_id=f"policy:{version}",
            artifact_type="policy",
            source=self.source,
            status="success",
            evidence={
                "active_version": version,
                "active_window_days": window_days,
                "effective": front.get("effective"),
                "superseded": front.get("superseded"),
            },
            metadata={"ref": raw.ref},
        )

    def verify(
        self, claim: StructuredClaim, artifact: NormalizedArtifact | None
    ) -> ConnectorResult:
        if artifact is None:
            return ConnectorResult(
                status=VerificationStatus.UNKNOWN,
                reason="Policy artifact unavailable.",
                claim_id=claim.claim_id,
                confidence=0.0,
            )

        active_version = str(artifact.evidence.get("active_version", "")).lower()
        claimed_version = claim.entities.get("policy_version")
        if claimed_version and str(claimed_version).lower() != active_version:
            return ConnectorResult(
                status=VerificationStatus.STALE,
                failure_type=FailureType.STALE_ARTIFACT,
                reason=f"Claim used {claimed_version}; active policy is {active_version}.",
                claim_id=claim.claim_id,
                artifact_id=artifact.artifact_id,
                confidence=0.98,
                evidence=artifact.evidence,
            )

        claimed_window = claim.entities.get("window_days")
        active_window = artifact.evidence.get("active_window_days")
        if claimed_window is not None and active_window is not None:
            try:
                claimed_days = int(claimed_window)
            except (TypeError, ValueError):
                claimed_days = None
            if claimed_days is not None and claimed_days != int(active_window):
                return ConnectorResult(
                    status=VerificationStatus.FAILED,
                    failure_type=FailureType.POLICY_MISMATCH,
                    reason=(
                        f"Claim used a {claimed_days}-day window; "
                        f"active policy is {active_window} days."
                    ),
                    claim_id=claim.claim_id,
                    artifact_id=artifact.artifact_id,
                    confidence=0.98,
                    evidence=artifact.evidence,
                )

        return ConnectorResult(
            status=VerificationStatus.VERIFIED,
            reason="Claim matches the active policy.",
            claim_id=claim.claim_id,
            artifact_id=artifact.artifact_id,
            confidence=0.98,
            evidence=artifact.evidence,
        )
