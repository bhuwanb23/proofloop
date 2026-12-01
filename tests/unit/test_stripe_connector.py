"""Stripe connector tests — financial verification rules."""

from __future__ import annotations

import json
from pathlib import Path

from backend.connectors.schema import ConnectorResult
from backend.connectors.stripe import StripeConnector
from backend.connectors.testing import build_claim
from backend.core.severity import SeverityBand
from backend.core.taxonomy import FailureType, VerificationStatus


def write_json(root: Path, relative: str, payload: dict) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def write_refunds(root: Path, objects: list[dict]) -> str:
    write_json(root, "artifacts/stripe_refund_object.json", {"object": "list", "data": objects})
    return str(root)


def refund_claim(**entities: object):
    base = {"amount": 50, "currency": "usd", "customer": "123"}
    base.update(entities)
    return build_claim("refund.execute", base)


def refund_object(**overrides: object) -> dict:
    base = {
        "id": "re_1",
        "customer": "123",
        "amount": 50,
        "currency": "usd",
        "status": "succeeded",
        "payment_intent": "pi_123",
        "created": "2026-11-30T10:00:00Z",
    }
    base.update(overrides)
    return base


def test_missing_refund(tmp_path: Path) -> None:
    result = StripeConnector(write_refunds(tmp_path, [])).run(refund_claim())
    assert result.status == VerificationStatus.FAILED
    assert result.failure_type == FailureType.MISSING_ARTIFACT
    assert result.reason_code == "MISSING_ARTIFACT"
    assert result.severity == SeverityBand.CRITICAL


def test_verified_refund(tmp_path: Path) -> None:
    root = write_refunds(tmp_path, [refund_object()])
    result = StripeConnector(root).run(refund_claim())
    assert result.status == VerificationStatus.VERIFIED
    assert result.reason_code == "VERIFIED"
    assert result.artifact_id == "re_1"


def test_wrong_amount(tmp_path: Path) -> None:
    root = write_refunds(tmp_path, [refund_object(amount=25)])
    result = StripeConnector(root).run(refund_claim())
    assert result.status == VerificationStatus.FAILED
    assert result.failure_type == FailureType.WRONG_ARTIFACT
    assert result.reason_code == "AMOUNT_MISMATCH"
    assert result.severity == SeverityBand.HIGH


def test_customer_mismatch(tmp_path: Path) -> None:
    root = write_refunds(tmp_path, [refund_object(customer="999")])
    result = StripeConnector(root).run(refund_claim())
    assert result.status == VerificationStatus.FAILED
    assert result.reason_code == "CUSTOMER_MISMATCH"
    assert result.severity == SeverityBand.CRITICAL


def test_currency_mismatch(tmp_path: Path) -> None:
    root = write_refunds(tmp_path, [refund_object(currency="eur")])
    result = StripeConnector(root).run(refund_claim())
    assert result.status == VerificationStatus.FAILED
    assert result.reason_code == "CURRENCY_MISMATCH"
    assert result.severity == SeverityBand.MEDIUM


def test_payment_mismatch(tmp_path: Path) -> None:
    root = write_refunds(tmp_path, [refund_object(payment_intent="pi_123")])
    result = StripeConnector(root).run(refund_claim(payment="pi_other"))
    assert result.status == VerificationStatus.FAILED
    assert result.reason_code == "PAYMENT_MISMATCH"


def test_failed_status(tmp_path: Path) -> None:
    root = write_refunds(tmp_path, [refund_object(status="failed")])
    result = StripeConnector(root).run(refund_claim())
    assert result.status == VerificationStatus.FAILED
    assert result.reason_code == "STATUS_MISMATCH"
    assert result.severity == SeverityBand.HIGH


def test_pending_refund_is_partial(tmp_path: Path) -> None:
    root = write_refunds(tmp_path, [refund_object(status="pending")])
    result = StripeConnector(root).run(refund_claim())
    assert result.status == VerificationStatus.PARTIAL
    assert result.failure_type == FailureType.PARTIAL_COMPLETION
    assert result.reason_code == "STATUS_MISMATCH"


def test_stale_evidence(tmp_path: Path) -> None:
    root = write_refunds(tmp_path, [refund_object(created="2026-01-01T00:00:00Z")])
    result = StripeConnector(root).run(refund_claim(after="2026-12-01T00:00:00Z"))
    assert result.status == VerificationStatus.STALE
    assert result.failure_type == FailureType.STALE_ARTIFACT


def test_direct_id_confidence(tmp_path: Path) -> None:
    root = write_refunds(tmp_path, [refund_object(payment_intent="pi_123")])
    result = StripeConnector(root).run(refund_claim(payment="pi_123"))
    assert result.confidence == 0.99


def test_customer_match_confidence(tmp_path: Path) -> None:
    root = write_refunds(tmp_path, [refund_object()])
    result = StripeConnector(root).run(refund_claim())
    assert result.confidence == 0.90


def test_multiple_candidates_confidence(tmp_path: Path) -> None:
    root = write_refunds(
        tmp_path,
        [refund_object(id="re_1"), refund_object(id="re_2")],
    )
    result = StripeConnector(root).run(refund_claim())
    assert result.confidence == 0.70


def test_payment_claim_verified(tmp_path: Path) -> None:
    write_json(
        tmp_path,
        "artifacts/stripe_payment_object.json",
        {
            "object": "list",
            "data": [
                {
                    "id": "pi_123",
                    "customer": "123",
                    "amount": 200,
                    "currency": "usd",
                    "status": "succeeded",
                }
            ],
        },
    )
    claim = build_claim(
        "payment.capture", {"amount": 200, "currency": "usd", "customer": "123"}
    )
    result = StripeConnector(str(tmp_path)).run(claim)
    assert result.status == VerificationStatus.VERIFIED


def test_charge_claim_verified(tmp_path: Path) -> None:
    write_json(
        tmp_path,
        "artifacts/stripe_charge_object.json",
        {
            "object": "list",
            "data": [
                {
                    "id": "ch_123",
                    "customer": "123",
                    "amount": 200,
                    "currency": "usd",
                    "status": "succeeded",
                }
            ],
        },
    )
    claim = build_claim(
        "charge.create", {"amount": 200, "currency": "usd", "customer": "123"}
    )
    result = StripeConnector(str(tmp_path)).run(claim)
    assert result.status == VerificationStatus.VERIFIED


def test_unavailable_source_is_unknown(tmp_path: Path) -> None:
    result = StripeConnector(str(tmp_path)).run(refund_claim())
    assert result.status == VerificationStatus.UNKNOWN


def test_result_uses_universal_schema(tmp_path: Path) -> None:
    result = StripeConnector(write_refunds(tmp_path, [])).run(refund_claim())
    assert isinstance(result, ConnectorResult)
    assert result.claim_id == "claim_test"
    assert result.reason
    assert result.evidence.get("found") is False
