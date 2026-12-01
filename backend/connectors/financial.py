"""Normalized financial artifacts.

Raw Stripe payloads never reach the verification engine. These models are the
internal representation of money movement.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel

STATUS_MAP = {
    "succeeded": "success",
    "success": "success",
    "paid": "success",
    "captured": "success",
    "pending": "partial",
    "processing": "partial",
    "requires_action": "partial",
    "failed": "failed",
    "canceled": "failed",
    "cancelled": "failed",
    "expired": "failed",
}


class RefundArtifact(BaseModel):
    artifact_id: str
    artifact_type: str = "refund"
    amount: float
    currency: str = "usd"
    status: str = "unknown"
    customer: str | None = None
    payment_id: str | None = None
    charge_id: str | None = None
    created_at: str | None = None


class PaymentArtifact(BaseModel):
    artifact_id: str
    artifact_type: str = "payment"
    amount: float
    currency: str = "usd"
    status: str = "unknown"
    customer: str | None = None
    payment_id: str | None = None
    created_at: str | None = None


class ChargeArtifact(BaseModel):
    artifact_id: str
    artifact_type: str = "charge"
    amount: float
    currency: str = "usd"
    status: str = "unknown"
    customer: str | None = None
    charge_id: str | None = None
    created_at: str | None = None


def _number(value: Any) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def _status(value: Any) -> str:
    return STATUS_MAP.get(str(value or "").lower(), "unknown")


def _text(value: Any) -> str | None:
    if value is None or value == "":
        return None
    return str(value)


def from_refund(obj: dict[str, Any]) -> RefundArtifact:
    return RefundArtifact(
        artifact_id=str(obj.get("id") or "refund_unknown"),
        amount=_number(obj.get("amount")),
        currency=str(obj.get("currency") or "usd").lower(),
        status=_status(obj.get("status")),
        customer=_text(obj.get("customer")),
        payment_id=_text(obj.get("payment_intent")),
        charge_id=_text(obj.get("charge")),
        created_at=_text(obj.get("created") or obj.get("created_at")),
    )


def from_payment(obj: dict[str, Any]) -> PaymentArtifact:
    return PaymentArtifact(
        artifact_id=str(obj.get("id") or obj.get("payment_intent") or "payment_unknown"),
        amount=_number(obj.get("amount")),
        currency=str(obj.get("currency") or "usd").lower(),
        status=_status(obj.get("status")),
        customer=_text(obj.get("customer")),
        payment_id=_text(obj.get("id") or obj.get("payment_intent")),
        created_at=_text(obj.get("created") or obj.get("created_at")),
    )


def from_charge(obj: dict[str, Any]) -> ChargeArtifact:
    return ChargeArtifact(
        artifact_id=str(obj.get("id") or "charge_unknown"),
        amount=_number(obj.get("amount")),
        currency=str(obj.get("currency") or "usd").lower(),
        status=_status(obj.get("status")),
        customer=_text(obj.get("customer")),
        charge_id=_text(obj.get("id")),
        created_at=_text(obj.get("created") or obj.get("created_at")),
    )
