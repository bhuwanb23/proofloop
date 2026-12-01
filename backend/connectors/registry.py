"""Connector registry and router.

Claims are routed by capability (``supports``), not by source-specific branches.
Adding a connector requires no change to the verification engine.
"""

from __future__ import annotations

from collections.abc import Iterable

from backend.claim_intelligence.schema import StructuredClaim
from backend.connectors.base import ArtifactConnector
from backend.connectors.git import GitConnector
from backend.connectors.policy import PolicyConnector
from backend.connectors.schema import ConnectorResult, unknown_result
from backend.connectors.stripe import StripeConnector


class ConnectorRegistry:
    """Discovery and routing for artifact connectors."""

    def __init__(self, connectors: Iterable[ArtifactConnector] | None = None) -> None:
        self._connectors: list[ArtifactConnector] = list(connectors or [])

    def register(self, connector: ArtifactConnector) -> None:
        self._connectors.append(connector)

    @property
    def connectors(self) -> tuple[ArtifactConnector, ...]:
        return tuple(self._connectors)

    def for_claim(self, claim: StructuredClaim) -> list[ArtifactConnector]:
        """Return every connector that claims to support this claim."""
        matched: list[ArtifactConnector] = []
        for connector in self._connectors:
            try:
                if connector.supports(claim):
                    matched.append(connector)
            except Exception:  # noqa: BLE001 - a broken connector must not block routing
                continue
        return matched

    def route(self, claim: StructuredClaim) -> ConnectorResult:
        """Route a claim to the first supporting connector."""
        for connector in self.for_claim(claim):
            return connector.run(claim)
        return unknown_result(
            claim.claim_id,
            f"No connector supports claim type '{claim.claim_type}'.",
            "registry",
        )

    def route_all(self, claims: Iterable[StructuredClaim]) -> list[ConnectorResult]:
        """Route every claim independently; one failure never blocks the rest."""
        return [self.route(claim) for claim in claims]


def default_registry(fixtures_root: str | None = None) -> ConnectorRegistry:
    """Build the MVP registry with the three locked connectors."""
    return ConnectorRegistry(
        [
            StripeConnector(fixtures_root),
            GitConnector(fixtures_root),
            PolicyConnector(fixtures_root),
        ]
    )
