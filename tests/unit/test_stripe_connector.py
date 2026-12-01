"""Stripe connector tests."""

from __future__ import annotations

import json
from pathlib import Path

from backend.connectors.schema import ConnectorResult
from backend.connectors.stripe import StripeConnector
from backend.connectors.testing import build_claim
from backend.core.taxonomy import FailureType, VerificationStatus


def write_refunds(root: Path, objects: list[dict]) -> str:
    artifacts = root / "artifacts"
    artifacts.mkdir(parents=True, exist_ok=True)
    (artifacts / "stripe_refund_object.json").write_text(
        json.dumps({"object": "list", "data": objects}), encoding="utf-8"
    )
    return str(root)


def refund_claim():
    return build_claim("refund.execute", {"amount": 50, "currency": "usd", "customer": "123"})


def test_missing_refund(tmp_path: Path) -> None:
    result = StripeConnector(write_refunds(tmp_path, [])).run(refund_claim())
    assert result.status == VerificationStatus.FAILED
    assert result.failure_type == FailureType.MISSING_ARTIFACT


def test_verified_refund(tmp_path: Path) -> None:
    root = write_refunds(
        tmp_path,
        [{"id": "re_1", "customer": "123", "amount": 50, "status": "succeeded"}],
    )
    result = StripeConnector(root).run(refund_claim())
    assert result.status == VerificationStatus.VERIFIED
    assert result.artifact_id == "re_1"


def test_wrong_amount(tmp_path: Path) -> None:
    root = write_refunds(
        tmp_path,
        [{"id": "re_1", "customer": "123", "amount": 25, "status": "succeeded"}],
    )
    result = StripeConnector(root).run(refund_claim())
    assert result.status == VerificationStatus.FAILED
    assert result.failure_type == FailureType.WRONG_ARTIFACT


def test_pending_refund_is_partial(tmp_path: Path) -> None:
    root = write_refunds(
        tmp_path,
        [{"id": "re_1", "customer": "123", "amount": 50, "status": "pending"}],
    )
    result = StripeConnector(root).run(refund_claim())
    assert result.status == VerificationStatus.PARTIAL
    assert result.failure_type == FailureType.PARTIAL_COMPLETION


def test_unavailable_source_is_unknown(tmp_path: Path) -> None:
    result = StripeConnector(str(tmp_path)).run(refund_claim())
    assert result.status == VerificationStatus.UNKNOWN


def test_result_uses_universal_schema(tmp_path: Path) -> None:
    result = StripeConnector(write_refunds(tmp_path, [])).run(refund_claim())
    assert isinstance(result, ConnectorResult)
    assert result.claim_id == "claim_test"
    assert result.reason
