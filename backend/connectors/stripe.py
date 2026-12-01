"""Stripe connector (fixture-backed).

Verifies financial claims: refund.execute, payment.capture, charge.create.
Stage 3.4 swaps the fixture reader for the live Stripe test-mode API; the
fetch/normalize/verify contract stays identical.
"""

from __future__ import annotations

from typing import Any

from backend.claim_intelligence.ontology import ClaimAction
from backend.claim_intelligence.schema import StructuredClaim
from backend.connectors.base import ArtifactConnector
from backend.connectors.fixtures import read_json
from backend.connectors.schema import ConnectorResult, NormalizedArtifact, RawEvidence
from backend.core.taxonomy import FailureType, VerificationStatus

REFUND_FIXTURE = "artifacts/stripe_refund_object.json"
PAYMENT_FIXTURE = "artifacts/stripe_payment_object.json"

STATUS_MAP = {
    "succeeded": "success",
    "success": "success",
    "pending": "partial",
    "failed": "failed",
    "canceled": "failed",
    "cancelled": "failed",
}

FINANCIAL_ACTIONS = {
    ClaimAction.REFUND_EXECUTE.value,
    ClaimAction.PAYMENT_CAPTURE.value,
    ClaimAction.CHARGE_CREATE.value,
}


def _number(value: Any) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


class StripeConnector(ArtifactConnector):
    source = "stripe"

    def __init__(self, fixtures_root: str | None = None) -> None:
        self.fixtures_root = fixtures_root

    def supports(self, claim: StructuredClaim) -> bool:
        return claim.claim_type in FINANCIAL_ACTIONS

    def fetch(self, claim: StructuredClaim) -> RawEvidence | None:
        relative = (
            REFUND_FIXTURE
            if claim.claim_type == ClaimAction.REFUND_EXECUTE.value
            else PAYMENT_FIXTURE
        )
        payload = read_json(self.fixtures_root, relative)
        if payload is None:
            return None
        return RawEvidence(source=self.source, ref=relative, payload=payload)

    def normalize(
        self, raw: RawEvidence, claim: StructuredClaim
    ) -> NormalizedArtifact | None:
        data = raw.payload.get("data") if isinstance(raw.payload, dict) else None
        objects = data if isinstance(data, list) else []
        matched = self._match(objects, claim)
        status = "missing" if matched is None else STATUS_MAP.get(
            str(matched.get("status", "")).lower(), "unknown"
        )
        artifact_id = str((matched or {}).get("id") or f"stripe:{claim.claim_id}")
        return NormalizedArtifact(
            artifact_id=artifact_id,
            artifact_type="refund",
            source=self.source,
            status=status,
            evidence={
                "found": matched is not None,
                "matched": matched or {},
                "objects": len(objects),
            },
            metadata={"ref": raw.ref},
        )

    def verify(
        self, claim: StructuredClaim, artifact: NormalizedArtifact | None
    ) -> ConnectorResult:
        if artifact is None or not artifact.evidence.get("found"):
            return ConnectorResult(
                status=VerificationStatus.FAILED,
                failure_type=FailureType.MISSING_ARTIFACT,
                reason="Refund object not found in Stripe.",
                claim_id=claim.claim_id,
                artifact_id=artifact.artifact_id if artifact else None,
                confidence=0.98,
                evidence=artifact.evidence if artifact else {},
            )

        matched = artifact.evidence.get("matched", {})
        claimed_amount = _number(claim.entities.get("amount"))
        actual_amount = _number(matched.get("amount"))
        if (
            claimed_amount is not None
            and actual_amount is not None
            and claimed_amount != actual_amount
        ):
            return ConnectorResult(
                status=VerificationStatus.FAILED,
                failure_type=FailureType.WRONG_ARTIFACT,
                reason=f"Amount mismatch: claimed {claimed_amount}, actual {actual_amount}.",
                claim_id=claim.claim_id,
                artifact_id=artifact.artifact_id,
                confidence=0.98,
                evidence=artifact.evidence,
            )

        claimed_customer = claim.entities.get("customer")
        actual_customer = matched.get("customer")
        if (
            claimed_customer is not None
            and actual_customer is not None
            and str(claimed_customer) != str(actual_customer)
        ):
            return ConnectorResult(
                status=VerificationStatus.FAILED,
                failure_type=FailureType.WRONG_ARTIFACT,
                reason="Customer mismatch between claim and Stripe object.",
                claim_id=claim.claim_id,
                artifact_id=artifact.artifact_id,
                confidence=0.98,
                evidence=artifact.evidence,
            )

        if artifact.status == "failed":
            return ConnectorResult(
                status=VerificationStatus.FAILED,
                failure_type=FailureType.WRONG_ARTIFACT,
                reason="Stripe object status is failed.",
                claim_id=claim.claim_id,
                artifact_id=artifact.artifact_id,
                confidence=0.98,
                evidence=artifact.evidence,
            )

        if artifact.status == "partial":
            return ConnectorResult(
                status=VerificationStatus.PARTIAL,
                failure_type=FailureType.PARTIAL_COMPLETION,
                reason="Stripe object is still pending.",
                claim_id=claim.claim_id,
                artifact_id=artifact.artifact_id,
                confidence=0.98,
                evidence=artifact.evidence,
            )

        return ConnectorResult(
            status=VerificationStatus.VERIFIED,
            failure_type=None,
            reason="Stripe object matches the claim.",
            claim_id=claim.claim_id,
            artifact_id=artifact.artifact_id,
            confidence=0.98,
            evidence=artifact.evidence,
        )

    @staticmethod
    def _match(objects: list[Any], claim: StructuredClaim) -> dict[str, Any] | None:
        customer = claim.entities.get("customer")
        for obj in objects:
            if not isinstance(obj, dict):
                continue
            if customer is not None and str(obj.get("customer")) != str(customer):
                continue
            return obj
        return None
