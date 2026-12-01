"""Stripe connector — financial reality verification.

Answers one question: "The AI says money moved. Did money actually move?"

Supports refund.execute, payment.capture, charge.create. Evidence is fetched
from Stripe test mode (or a deterministic fixture), normalized into a financial
artifact, and compared against the claim.
"""

from __future__ import annotations

from typing import Any

from backend.claim_intelligence.ontology import ClaimAction
from backend.claim_intelligence.schema import StructuredClaim
from backend.connectors.base import ArtifactConnector
from backend.connectors.financial import (
    ChargeArtifact,
    PaymentArtifact,
    RefundArtifact,
    from_charge,
    from_payment,
    from_refund,
)
from backend.connectors.schema import ConnectorResult, NormalizedArtifact, RawEvidence
from backend.connectors.stripe_source import (
    CHARGE_FIXTURE,
    PAYMENT_FIXTURE,
    REFUND_FIXTURE,
    StripeSource,
    build_stripe_source,
)
from backend.core.severity import SeverityBand
from backend.core.taxonomy import FailureType, VerificationStatus

AMOUNT_TOLERANCE = 0.01

FINANCIAL_ACTIONS = {
    ClaimAction.REFUND_EXECUTE.value,
    ClaimAction.PAYMENT_CAPTURE.value,
    ClaimAction.CHARGE_CREATE.value,
}

KIND_BY_ACTION = {
    ClaimAction.REFUND_EXECUTE.value: "refund",
    ClaimAction.PAYMENT_CAPTURE.value: "payment",
    ClaimAction.CHARGE_CREATE.value: "charge",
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

    def __init__(
        self,
        fixtures_root: str | None = None,
        source: StripeSource | None = None,
        api_key: str | None = None,
        refund_fixture: str = REFUND_FIXTURE,
        payment_fixture: str = PAYMENT_FIXTURE,
        charge_fixture: str = CHARGE_FIXTURE,
    ) -> None:
        self.fixtures_root = fixtures_root
        self.stripe_source = source or build_stripe_source(
            api_key=api_key,
            fixtures_root=fixtures_root,
            refund_fixture=refund_fixture,
            payment_fixture=payment_fixture,
            charge_fixture=charge_fixture,
        )

    def supports(self, claim: StructuredClaim) -> bool:
        return claim.claim_type in FINANCIAL_ACTIONS

    def fetch(self, claim: StructuredClaim) -> RawEvidence | None:
        kind = KIND_BY_ACTION.get(claim.claim_type)
        if kind is None:
            return None
        if kind == "refund":
            objects = self.stripe_source.refunds(claim)
        elif kind == "payment":
            objects = self.stripe_source.payments(claim)
        else:
            objects = self.stripe_source.charges(claim)
        return RawEvidence(
            source=self.source,
            ref=kind,
            payload={"kind": kind, "objects": objects},
        )

    def normalize(
        self, raw: RawEvidence, claim: StructuredClaim
    ) -> NormalizedArtifact | None:
        payload = raw.payload if isinstance(raw.payload, dict) else {}
        kind = str(payload.get("kind") or "refund")
        objects = payload.get("objects")
        candidates = self._candidates(objects if isinstance(objects, list) else [], claim)

        if not candidates:
            return NormalizedArtifact(
                artifact_id=f"stripe:{claim.claim_id}",
                artifact_type=kind,
                source="stripe",
                status="missing",
                evidence={
                    "found": False,
                    "kind": kind,
                    "candidates": 0,
                    "objects": len(objects) if isinstance(objects, list) else 0,
                },
                metadata={"ref": raw.ref},
            )

        selected, confidence, candidate_count = candidates[0]
        financial = self._to_financial(kind, selected)
        return NormalizedArtifact(
            artifact_id=financial.artifact_id,
            artifact_type=kind,
            source="stripe",
            status=financial.status,
            evidence={
                "found": True,
                "kind": kind,
                "financial": financial.model_dump(),
                "confidence": confidence,
                "candidates": candidate_count,
                "objects": len(objects) if isinstance(objects, list) else 0,
            },
            metadata={"ref": raw.ref},
        )

    def verify(
        self, claim: StructuredClaim, artifact: NormalizedArtifact | None
    ) -> ConnectorResult:
        if artifact is None or not artifact.evidence.get("found"):
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.FAILED,
                failure_type=FailureType.MISSING_ARTIFACT,
                reason_code="MISSING_ARTIFACT",
                severity=SeverityBand.CRITICAL,
                reason="No matching financial object found in Stripe.",
                confidence=0.99,
            )

        financial = artifact.evidence.get("financial", {})
        confidence = float(artifact.evidence.get("confidence", 0.9))

        claimed_customer = claim.entities.get("customer")
        actual_customer = financial.get("customer")
        if (
            claimed_customer is not None
            and actual_customer is not None
            and str(claimed_customer) != str(actual_customer)
        ):
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.FAILED,
                failure_type=FailureType.WRONG_ARTIFACT,
                reason_code="CUSTOMER_MISMATCH",
                severity=SeverityBand.CRITICAL,
                reason="Refund/payment belongs to a different customer.",
                confidence=confidence,
            )

        claimed_currency = claim.entities.get("currency")
        actual_currency = financial.get("currency")
        if (
            claimed_currency is not None
            and actual_currency is not None
            and str(claimed_currency).lower() != str(actual_currency).lower()
        ):
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.FAILED,
                failure_type=FailureType.WRONG_ARTIFACT,
                reason_code="CURRENCY_MISMATCH",
                severity=SeverityBand.MEDIUM,
                reason=f"Currency mismatch: claimed {claimed_currency}, actual {actual_currency}.",
                confidence=confidence,
            )

        claimed_amount = _number(claim.entities.get("amount"))
        actual_amount = _number(financial.get("amount"))
        if (
            claimed_amount is not None
            and actual_amount is not None
            and abs(claimed_amount - actual_amount) > AMOUNT_TOLERANCE
        ):
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.FAILED,
                failure_type=FailureType.WRONG_ARTIFACT,
                reason_code="AMOUNT_MISMATCH",
                severity=SeverityBand.HIGH,
                reason=f"Amount mismatch: claimed {claimed_amount}, actual {actual_amount}.",
                confidence=confidence,
            )

        claimed_payment = claim.entities.get("payment") or claim.entities.get("payment_intent")
        actual_payment = financial.get("payment_id")
        if (
            claimed_payment is not None
            and actual_payment is not None
            and str(claimed_payment) != str(actual_payment)
        ):
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.FAILED,
                failure_type=FailureType.WRONG_ARTIFACT,
                reason_code="PAYMENT_MISMATCH",
                severity=SeverityBand.HIGH,
                reason="Artifact is attached to a different payment.",
                confidence=confidence,
            )

        status = financial.get("status")
        if status == "failed":
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.FAILED,
                failure_type=FailureType.WRONG_ARTIFACT,
                reason_code="STATUS_MISMATCH",
                severity=SeverityBand.HIGH,
                reason="Financial object status is failed.",
                confidence=confidence,
            )

        if status == "partial":
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.PARTIAL,
                failure_type=FailureType.PARTIAL_COMPLETION,
                reason_code="STATUS_MISMATCH",
                severity=SeverityBand.HIGH,
                reason="Financial object is still pending.",
                confidence=confidence,
            )

        if status == "unknown":
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.UNKNOWN,
                failure_type=None,
                reason_code=None,
                severity=None,
                reason="Financial object status is unknown.",
                confidence=0.5,
            )

        after = claim.entities.get("after")
        created = financial.get("created_at")
        if after is not None and created is not None and str(created) < str(after):
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.STALE,
                failure_type=FailureType.STALE_ARTIFACT,
                reason_code="STALE_ARTIFACT",
                severity=SeverityBand.MEDIUM,
                reason="Financial evidence predates the claim's reference time.",
                confidence=confidence,
            )

        return self._result(
            claim,
            artifact,
            status=VerificationStatus.VERIFIED,
            failure_type=None,
            reason_code="VERIFIED",
            severity=None,
            reason="Financial object matches the claim.",
            confidence=confidence,
        )

    @staticmethod
    def _result(
        claim: StructuredClaim,
        artifact: NormalizedArtifact | None,
        *,
        status: VerificationStatus,
        failure_type: FailureType | None,
        reason_code: str | None,
        severity: SeverityBand | None,
        reason: str,
        confidence: float,
    ) -> ConnectorResult:
        return ConnectorResult(
            status=status,
            failure_type=failure_type,
            reason=reason,
            claim_id=claim.claim_id,
            artifact_id=artifact.artifact_id if artifact else None,
            confidence=confidence,
            evidence=artifact.evidence if artifact else {},
            reason_code=reason_code,
            severity=severity,
        )

    @staticmethod
    def _candidates(
        objects: list[Any], claim: StructuredClaim
    ) -> list[tuple[dict[str, Any], float, int]]:
        dicts = [item for item in objects if isinstance(item, dict)]
        if not dicts:
            return []

        claimed_payment = claim.entities.get("payment") or claim.entities.get("payment_intent")
        claimed_charge = claim.entities.get("charge")
        if claimed_payment or claimed_charge:
            matched = [
                item
                for item in dicts
                if str(item.get("payment_intent") or "") == str(claimed_payment or "")
                or str(item.get("charge") or "") == str(claimed_charge or "")
            ]
            if matched:
                return [(matched[0], 0.99, len(matched))]

        claimed_customer = claim.entities.get("customer")
        if claimed_customer is not None:
            matched = [
                item
                for item in dicts
                if str(item.get("customer") or "") == str(claimed_customer)
            ]
            if matched:
                confidence = 0.90 if len(matched) == 1 else 0.70
                return [(matched[0], confidence, len(matched))]
            # Objects exist but none belong to the claimed customer. Select one so
            # verify() can report a customer mismatch instead of a missing artifact.
            confidence = 0.50 if len(dicts) > 1 else 0.90
            return [(dicts[0], confidence, len(dicts))]

        confidence = 0.90 if len(dicts) == 1 else 0.50
        return [(dicts[0], confidence, len(dicts))]

    @staticmethod
    def _to_financial(
        kind: str, obj: dict[str, Any]
    ) -> RefundArtifact | PaymentArtifact | ChargeArtifact:
        if kind == "payment":
            return from_payment(obj)
        if kind == "charge":
            return from_charge(obj)
        return from_refund(obj)
