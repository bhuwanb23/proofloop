"""Stripe evidence sources.

``FixtureStripeSource`` powers deterministic offline demos.
``LiveStripeSource`` talks to Stripe in test mode and is opt-in via an API key.
"""

from __future__ import annotations

from typing import Any, Protocol

import httpx

from backend.claim_intelligence.schema import StructuredClaim
from backend.connectors.base import ConnectorError
from backend.connectors.fixtures import read_json

REFUND_FIXTURE = "artifacts/stripe_refund_object.json"
PAYMENT_FIXTURE = "artifacts/stripe_payment_object.json"
CHARGE_FIXTURE = "artifacts/stripe_charge_object.json"


class StripeSource(Protocol):
    """Minimal evidence interface the connector depends on."""

    def refunds(self, claim: StructuredClaim) -> list[dict[str, Any]]: ...

    def payments(self, claim: StructuredClaim) -> list[dict[str, Any]]: ...

    def charges(self, claim: StructuredClaim) -> list[dict[str, Any]]: ...


class FixtureStripeSource:
    """Read Stripe-shaped snapshots from disk."""

    def __init__(
        self,
        fixtures_root: str | None = None,
        refund_fixture: str = REFUND_FIXTURE,
        payment_fixture: str = PAYMENT_FIXTURE,
        charge_fixture: str = CHARGE_FIXTURE,
    ) -> None:
        self.fixtures_root = fixtures_root
        self.refund_fixture = refund_fixture
        self.payment_fixture = payment_fixture
        self.charge_fixture = charge_fixture

    def _objects(self, relative_path: str) -> list[dict[str, Any]]:
        payload = read_json(self.fixtures_root, relative_path)
        if payload is None:
            raise ConnectorError(f"fixture not found: {relative_path}")
        data = payload.get("data") if isinstance(payload, dict) else None
        return [item for item in data if isinstance(item, dict)] if isinstance(data, list) else []

    def refunds(self, claim: StructuredClaim) -> list[dict[str, Any]]:
        return self._objects(self.refund_fixture)

    def payments(self, claim: StructuredClaim) -> list[dict[str, Any]]:
        return self._objects(self.payment_fixture)

    def charges(self, claim: StructuredClaim) -> list[dict[str, Any]]:
        return self._objects(self.charge_fixture)


class LiveStripeSource:
    """Stripe test-mode API source (read-only)."""

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.stripe.com/v1",
        timeout: float = 10.0,
    ) -> None:
        if not api_key:
            raise ConnectorError("STRIPE_API_KEY is required for live Stripe mode")
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _get(self, path: str, params: dict[str, Any]) -> list[dict[str, Any]]:
        try:
            response = httpx.get(
                f"{self.base_url}{path}",
                params=params,
                headers={"Authorization": f"Bearer {self.api_key}"},
                timeout=self.timeout,
            )
        except httpx.HTTPError as exc:
            raise ConnectorError(f"stripe request failed: {exc}") from exc

        if response.status_code >= 400:
            raise ConnectorError(f"stripe returned {response.status_code}")
        payload = response.json()
        data = payload.get("data") if isinstance(payload, dict) else None
        return [self._to_major_units(item) for item in data] if isinstance(data, list) else []

    @staticmethod
    def _to_major_units(obj: dict[str, Any]) -> dict[str, Any]:
        amount = obj.get("amount")
        if isinstance(amount, int):
            return {**obj, "amount": amount / 100}
        return obj

    def refunds(self, claim: StructuredClaim) -> list[dict[str, Any]]:
        params: dict[str, Any] = {}
        payment = claim.entities.get("payment") or claim.entities.get("payment_intent")
        charge = claim.entities.get("charge")
        if payment:
            params["payment_intent"] = payment
        elif charge:
            params["charge"] = charge
        else:
            params["limit"] = 100
        return self._get("/refunds", params)

    def payments(self, claim: StructuredClaim) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"limit": 100}
        customer = claim.entities.get("customer")
        if customer:
            params["customer"] = customer
        return self._get("/payment_intents", params)

    def charges(self, claim: StructuredClaim) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"limit": 100}
        customer = claim.entities.get("customer")
        if customer:
            params["customer"] = customer
        return self._get("/charges", params)


def build_stripe_source(
    api_key: str | None = None,
    fixtures_root: str | None = None,
    refund_fixture: str = REFUND_FIXTURE,
    payment_fixture: str = PAYMENT_FIXTURE,
    charge_fixture: str = CHARGE_FIXTURE,
) -> StripeSource:
    """Choose live Stripe when a key is configured, fixtures otherwise."""
    if api_key:
        return LiveStripeSource(api_key)
    return FixtureStripeSource(
        fixtures_root,
        refund_fixture=refund_fixture,
        payment_fixture=payment_fixture,
        charge_fixture=charge_fixture,
    )
